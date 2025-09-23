import os
from typing import List, Dict, Any
from dotenv import load_dotenv
from langchain_community.chat_models import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field
from tenacity import retry, stop_after_attempt, wait_exponential

# Load environment variables
load_dotenv()

class GameTestCase(BaseModel):
    """Model for a game test case"""
    title: str = Field(description="A short descriptive title for the test case")
    description: str = Field(description="Detailed description of what the test case verifies")
    steps: List[str] = Field(description="List of steps to execute the test case")
    expected_outcome: str = Field(description="What should happen when the test passes")
    complexity: int = Field(description="Estimated complexity (1-5)", ge=1, le=5)

class PlannerAgent:
    def __init__(self):
        """Initialize the PlannerAgent with LangChain components"""
        self.llm = ChatOpenAI(
            model_name=os.getenv("OPENAI_MODEL", "gpt-4"),
            temperature=float(os.getenv("TEMPERATURE", "0.7")),
        )
        self.parser = PydanticOutputParser(pydantic_object=GameTestCase)
        self.prompt = self._create_prompt_template()

    def _create_prompt_template(self) -> ChatPromptTemplate:
        """Create the prompt template for generating test cases"""
        template = """You are an expert game tester specializing in browser-based puzzle games.
        Generate a detailed test case for a Memory Card Matching Game with the following rules:
        - Game board has pairs of matching cards
        - Cards are face down initially
        - Player can flip two cards at a time
        - If cards match, they stay face up
        - If cards don't match, they flip back face down
        - Game ends when all pairs are matched

        Focus on testing: {focus_area}

        {format_instructions}

        Generate a specific, detailed test case that would effectively test this aspect of the game.
        """
        
        return ChatPromptTemplate.from_template(
            template=template,
            partial_variables={
                "format_instructions": self.parser.get_format_instructions()
            }
        )

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def generate_test_case(self, focus_area: str) -> GameTestCase:
        """Generate a single test case with the given focus area"""
        messages = self.prompt.format_messages(focus_area=focus_area)
        output = await self.llm.apredict_messages(messages)
        return self.parser.parse(output.content)

    async def generate_test_suite(self, num_cases: int = 20) -> List[GameTestCase]:
        """Generate a suite of test cases covering different aspects of the game"""
        focus_areas = [
            "Game initialization and board setup",
            "Basic card flipping mechanics",
            "Match validation logic",
            "Game state persistence",
            "Win condition detection",
            "Error handling and edge cases",
            "Performance under load",
            "Visual feedback and animations",
        ]
        
        test_cases = []
        # If num_cases > len(focus_areas), repeat focus_areas to reach num_cases
        expanded_focus_areas = (focus_areas * ((num_cases // len(focus_areas)) + 1))[:num_cases]
        for focus in expanded_focus_areas:
            test_case = await self.generate_test_case(focus)
            test_cases.append(test_case)
        
        return test_cases

    def validate_test_case(self, test_case: GameTestCase) -> Dict[str, Any]:
        """Validate a test case for executability and completeness"""
        validation = {
            "is_valid": True,
            "issues": [],
            "warnings": []
        }

        # Check if steps are actionable
        if not test_case.steps or len(test_case.steps) < 2:
            validation["is_valid"] = False
            validation["issues"].append("Test case must have at least 2 steps")

        # Check complexity range
        if not 1 <= test_case.complexity <= 5:
            validation["is_valid"] = False
            validation["issues"].append("Complexity must be between 1 and 5")

        # Check for empty fields
        for field, value in test_case.dict().items():
            if not value:
                validation["is_valid"] = False
                validation["issues"].append(f"{field} cannot be empty")

        return validation
