"""
Markov chain-based name generation.
Uses markovify library to train on example names and generate new ones.
"""

import random
from typing import List


class MarkovNameGenerator:
    """Generate names using Markov chains."""

    def __init__(self, example_names: List[str], state_size: int = 2):
        """
        Initialize Markov generator with example names.

        Args:
            example_names: List of example names to train on
            state_size: Markov chain state size (higher = more faithful to examples)
        """
        self.example_names = example_names
        self.state_size = state_size
        self.model = self._build_model()

    def _build_model(self):
        """Build a simple character-level Markov chain."""
        # Simple implementation without markovify dependency for now
        # Build character transition probabilities
        transitions = {}

        for name in self.example_names:
            # Add start marker
            name = "^" + name.lower() + "$"

            # Build transitions
            for i in range(len(name) - self.state_size):
                state = name[i:i + self.state_size]
                next_char = name[i + self.state_size]

                if state not in transitions:
                    transitions[state] = []
                transitions[state].append(next_char)

        return transitions

    def generate(self, num_candidates: int = 10, max_length: int = 15, min_length: int = 3) -> List[str]:
        """
        Generate name candidates using Markov model.

        Args:
            num_candidates: Number of names to generate
            max_length: Maximum name length
            min_length: Minimum name length

        Returns:
            List of generated name candidates
        """
        candidates = []
        attempts = 0
        max_attempts = num_candidates * 10

        while len(candidates) < num_candidates and attempts < max_attempts:
            attempts += 1
            name = self._generate_single()

            if name and min_length <= len(name) <= max_length:
                # Capitalize first letter
                name = name.capitalize()

                # Avoid duplicates
                if name not in candidates and name not in self.example_names:
                    candidates.append(name)

        return candidates

    def _generate_single(self) -> str:
        """Generate a single name."""
        if not self.model:
            return ""

        # Start with the start marker
        current_state = "^" * self.state_size
        name = ""
        max_iterations = 20

        for _ in range(max_iterations):
            if current_state not in self.model:
                # Try to find a similar state
                possible_states = [s for s in self.model.keys() if s.startswith(current_state[-1])]
                if not possible_states:
                    break
                current_state = random.choice(possible_states)

            # Get next character
            next_char = random.choice(self.model[current_state])

            # End marker reached
            if next_char == "$":
                break

            # Skip start marker
            if next_char != "^":
                name += next_char

            # Update state
            current_state = current_state[1:] + next_char

        return name


def generate_markov_names(example_names: List[str], count: int = 5) -> List[str]:
    """
    Convenience function to generate names using Markov chains.

    Args:
        example_names: List of example names to train on
        count: Number of names to generate

    Returns:
        List of generated names
    """
    if not example_names or len(example_names) < 3:
        # Not enough examples, return random combinations
        return []

    generator = MarkovNameGenerator(example_names)
    return generator.generate(num_candidates=count)
