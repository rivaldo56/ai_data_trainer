"""
Quality Evaluator - The Quality Inspector

This module handles quality evaluation of training examples with real metrics.
Uses NLP techniques for comprehensive quality assessment.
"""

import re
from typing import List, Dict, Set
from collections import Counter
from .models import TrainingExample, Dataset, QualityMetrics, QualityReport, TaskType
from .core.logging import get_logger
from .core.config import settings


class QualityEvaluator:
    """
    Evaluates quality of training examples and datasets using multiple metrics.
    
    Features:
    - Length validation
    - Diversity checking
    - Coherence analysis
    - Completeness verification
    - Task-specific evaluation
    """
    
    def __init__(self, min_quality_score: float = None):
        """
        Initialize the quality evaluator.
        
        Args:
            min_quality_score: Minimum acceptable quality score
        """
        self.logger = get_logger("QualityEvaluator")
        self.min_quality_score = min_quality_score or settings.min_quality_score
        
        # Common issues to detect
        self.placeholder_patterns = [
            r'\[.*?\]',  # [placeholder]
            r'<.*?>',    # <placeholder>
            r'xxx+',     # xxx, xxxx
            r'\.\.\.+',  # ...
            r'TODO',
            r'FIXME',
            r'placeholder',
            r'example',
        ]
        
        self.logger.info(
            f"QualityEvaluator initialized (min_score={self.min_quality_score})"
        )
    
    async def evaluate_example(self, example: TrainingExample) -> QualityMetrics:
        """
        Evaluate a single training example with comprehensive metrics.
        
        Args:
            example: Training example to evaluate
        
        Returns:
            QualityMetrics with detailed scores
        """
        self.logger.debug(f"Evaluating example: {example.id}")
        
        # Calculate various quality scores
        relevance_score = self._check_relevance(example)
        coherence_score = self._check_coherence(example)
        completeness_score = self._check_completeness(example)
        
        # Calculate overall score (weighted average)
        overall_score = (
            relevance_score * 0.4 +
            coherence_score * 0.3 +
            completeness_score * 0.3
        )
        
        # Determine if acceptable
        is_acceptable = overall_score >= self.min_quality_score
        
        # Generate reason
        if is_acceptable:
            reason = "Passes all quality checks"
        else:
            issues = []
            if relevance_score < 0.7:
                issues.append("low relevance")
            if coherence_score < 0.7:
                issues.append("low coherence")
            if completeness_score < 0.7:
                issues.append("incomplete")
            reason = f"Failed: {', '.join(issues)}"
        
        return QualityMetrics(
            overall_score=overall_score,
            relevance_score=relevance_score,
            coherence_score=coherence_score,
            completeness_score=completeness_score,
            is_acceptable=is_acceptable,
            reason=reason,
            details={
                "input_length": len(example.input_text),
                "output_length": len(example.output_text),
                "task_type": example.task_type.value
            }
        )
    
    async def evaluate_dataset(
        self,
        dataset: Dataset,
        detailed: bool = True
    ) -> QualityReport:
        """
        Evaluate an entire dataset.
        
        Args:
            dataset: Dataset to evaluate
            detailed: Whether to include detailed metrics
        
        Returns:
            QualityReport with comprehensive evaluation
        """
        self.logger.info(f"Evaluating dataset: {dataset.id}")
        
        total_examples = len(dataset.examples)
        acceptable_count = 0
        total_score = 0.0
        
        # Evaluate each example
        for example in dataset.examples:
            metrics = await self.evaluate_example(example)
            total_score += metrics.overall_score
            if metrics.is_acceptable:
                acceptable_count += 1
        
        # Calculate overall metrics
        overall_score = total_score / total_examples if total_examples > 0 else 0.0
        passed = overall_score >= self.min_quality_score
        
        # Generate recommendations
        recommendations = self._generate_recommendations(
            overall_score,
            acceptable_count,
            total_examples
        )
        
        report = QualityReport(
            dataset_id=dataset.id,
            overall_score=overall_score,
            passed=passed,
            total_examples=total_examples,
            acceptable_examples=acceptable_count,
            recommendations=recommendations
        )
        
        self.logger.info(
            f"Dataset evaluation complete: {acceptable_count}/{total_examples} "
            f"acceptable (score: {overall_score:.2f})"
        )
        
        return report
    
    def _check_relevance(self, example: TrainingExample) -> float:
        """
        Check if output is relevant to input using lexical overlap.
        
        Returns:
            Score between 0.0 and 1.0
        """
        input_words = set(example.input_text.lower().split())
        output_words = set(example.output_text.lower().split())
        
        # Remove common stop words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'is', 'are', 'was', 'were'}
        input_words = input_words - stop_words
        output_words = output_words - stop_words
        
        if not input_words:
            return 0.5
        
        # Calculate Jaccard similarity
        intersection = input_words & output_words
        union = input_words | output_words
        
        similarity = len(intersection) / len(union) if union else 0.0
        
        # Check for placeholder text
        has_placeholder = any(
            re.search(pattern, example.output_text, re.IGNORECASE)
            for pattern in self.placeholder_patterns
        )
        
        if has_placeholder:
            similarity *= 0.5
        
        # Ensure minimum length
        if len(example.output_text) < 10:
            similarity *= 0.5
        
        return min(similarity * 2.0, 1.0)  # Scale up to use full range
    
    def _check_coherence(self, example: TrainingExample) -> float:
        """
        Check if output is coherent and well-formed.
        
        Returns:
            Score between 0.0 and 1.0
        """
        score = 1.0
        text = example.output_text
        
        # Check minimum length
        if len(text) < 20:
            score *= 0.5
        
        # Check sentence structure
        sentences = text.split('.')
        if len(sentences) < 1:
            score *= 0.7
        
        # Check for repeated words (sign of poor generation)
        words = text.lower().split()
        if len(words) > 0:
            word_counts = Counter(words)
            max_repetition = max(word_counts.values())
            if max_repetition > len(words) * 0.3:  # More than 30% repetition
                score *= 0.6
        
        # Check for incomplete sentences
        if text.strip() and not text.strip()[-1] in '.!?':
            score *= 0.9
        
        # Check for excessive capitalization
        if len(text) > 0:
            cap_ratio = sum(1 for c in text if c.isupper()) / len(text)
            if cap_ratio > 0.5:
                score *= 0.7
        
        return max(score, 0.0)
    
    def _check_completeness(self, example: TrainingExample) -> float:
        """
        Check if output is complete and not truncated.
        
        Returns:
            Score between 0.0 and 1.0
        """
        score = 1.0
        text = example.output_text
        
        # Check if both input and output exist
        if not example.input_text or not example.output_text:
            return 0.0
        
        # Check for truncation indicators
        truncation_indicators = ['...', '…', '[truncated]', '[...]']
        if any(ind in text for ind in truncation_indicators):
            score *= 0.5
        
        # Check for task-specific completeness
        if example.task_type == TaskType.QA:
            # Q&A should have substantial answer
            if len(text) < 30:
                score *= 0.6
        elif example.task_type == TaskType.SUMMARIZATION:
            # Summary should be shorter than input but substantial
            input_len = len(example.input_text.split())
            output_len = len(text.split())
            if output_len > input_len:
                score *= 0.7  # Summary shouldn't be longer than original
            if output_len < 10:
                score *= 0.6  # But should have some length
        elif example.task_type == TaskType.CLASSIFICATION:
            # Classification should have a clear category
            if len(text.split()) > 5:
                score *= 0.8  # Categories should be short
        
        # Check for proper endings
        if text.strip() and not text.strip()[-1] in '.!?:':
            score *= 0.9
        
        return max(score, 0.0)
    
    def _generate_recommendations(
        self,
        overall_score: float,
        acceptable_count: int,
        total_count: int
    ) -> List[str]:
        """Generate recommendations based on evaluation."""
        recommendations = []
        
        acceptance_rate = acceptable_count / total_count if total_count > 0 else 0
        
        if overall_score < 0.6:
            recommendations.append("Overall quality is low. Consider improving source documents.")
        
        if acceptance_rate < 0.7:
            recommendations.append(
                f"Only {acceptance_rate:.1%} of examples are acceptable. "
                "Review task templates and generation parameters."
            )
        
        if overall_score >= 0.8:
            recommendations.append("Dataset quality is good! Ready for training.")
        
        return recommendations
