"""
Type definitions and data models for the AI Grader Backend.
Equivalent to TypeScript interfaces in types.ts
"""
from dataclasses import dataclass, asdict, field
from typing import List, Dict, Any, Optional
import json


@dataclass
class SolutionDetail:
    """Represents a solution with Hebrew and English versions."""
    hebrew: str
    english: str

    def to_dict(self) -> Dict[str, str]:
        return asdict(self)


@dataclass
class AnswerDetail:
    """Represents an answer with Hebrew and English versions."""
    hebrew: str
    english: str

    def to_dict(self) -> Dict[str, str]:
        return asdict(self)


@dataclass
class SolutionPart:
    """Represents a part of a solution (e.g., a, b, א, ב)."""
    part_label: str
    solution: SolutionDetail
    answer: AnswerDetail

    def to_dict(self) -> Dict[str, Any]:
        return {
            "partLabel": self.part_label,
            "solution": self.solution.to_dict(),
            "answer": self.answer.to_dict(),
        }


@dataclass
class QuestionSolution:
    """Represents a complete question with its solutions."""
    question_number: int
    page_number: int
    parts: List[SolutionPart]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "questionNumber": self.question_number,
            "pageNumber": self.page_number,
            "parts": [part.to_dict() for part in self.parts],
        }


@dataclass
class TeacherSolution:
    """Represents a parsed teacher's solution key."""
    overall_score: int
    solutions: List[QuestionSolution]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "overallScore": self.overall_score,
            "solutions": [sol.to_dict() for sol in self.solutions],
        }

    def to_json(self) -> str:
        return json.dumps(self.to_dict())

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "TeacherSolution":
        """Create TeacherSolution from API response dictionary."""
        solutions = []
        for sol_data in data.get("solutions", []):
            parts = []
            for part_data in sol_data.get("parts", []):
                solution = SolutionDetail(
                    hebrew=part_data["solution"]["hebrew"],
                    english=part_data["solution"]["english"],
                )
                answer = AnswerDetail(
                    hebrew=part_data["answer"]["hebrew"],
                    english=part_data["answer"]["english"],
                )
                parts.append(
                    SolutionPart(
                        part_label=part_data["partLabel"],
                        solution=solution,
                        answer=answer,
                    )
                )
            solutions.append(
                QuestionSolution(
                    question_number=sol_data["questionNumber"],
                    page_number=sol_data["pageNumber"],
                    parts=parts,
                )
            )
        return cls(overall_score=data["overallScore"], solutions=solutions)


@dataclass
class ResultItem:
    """Represents grading results for a question."""
    question_number: int
    page_number: int
    your_answer: str
    errors: str
    correct_solutions: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "questionNumber": self.question_number,
            "pageNumber": self.page_number,
            "yourAnswer": self.your_answer,
            "errors": self.errors,
            "correctSolutions": self.correct_solutions,
        }


@dataclass
class GradingReport:
    """Represents a complete grading report."""
    overall_score: int
    teacher_feedback: str
    area_of_improvement: str
    results: List[ResultItem]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "overallScore": self.overall_score,
            "teacherFeedback": self.teacher_feedback,
            "areaOfImprovement": self.area_of_improvement,
            "results": [result.to_dict() for result in self.results],
        }

    def to_json(self) -> str:
        return json.dumps(self.to_dict())

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "GradingReport":
        """Create GradingReport from API response dictionary."""
        results = []
        for result_data in data.get("results", []):
            results.append(
                ResultItem(
                    question_number=result_data["questionNumber"],
                    page_number=result_data["pageNumber"],
                    your_answer=result_data["yourAnswer"],
                    errors=result_data["errors"],
                    correct_solutions=result_data["correctSolutions"],
                )
            )
        return cls(
            overall_score=data["overallScore"],
            teacher_feedback=data["teacherFeedback"],
            area_of_improvement=data["areaOfImprovement"],
            results=results,
        )
