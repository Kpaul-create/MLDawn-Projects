from pydantic import BaseModel, Field
from typing import List

class CodeSubmission(BaseModel):
    code: str = Field(..., description="The source code to analyze.")
    language: str = Field(..., description="The programming language of the code (e.g., 'python', 'java', 'cpp').")

class Bottleneck(BaseModel):
    line_number: int = Field(..., description="The approximate line number of the bottleneck.")
    description: str = Field(..., description="Description of the bottleneck (e.g., 'Nested loops causing O(n^2) performance').")

class RefactoringStep(BaseModel):
    step_number: int
    title: str
    explanation: str
    code_snippet: str = ""

class AnalysisResult(BaseModel):
    time_complexity: str = Field(..., description="The time complexity of the original code (e.g., 'O(n^2)').")
    space_complexity: str = Field(..., description="The space complexity of the original code (e.g., 'O(1)').")
    bottlenecks: List[Bottleneck] = Field(..., description="List of identified performance bottlenecks.")
    refactoring_roadmap: List[RefactoringStep] = Field(..., description="Step-by-step guide to optimize the code.")
    optimized_code: str = Field(..., description="The final optimized code snippet.")
