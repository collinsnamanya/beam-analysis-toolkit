"""
Support reaction calculations using equilibrium equations.
Implements method of superposition for multiple load cases.
"""
import numpy as np


class SupportReactionSolver:
    """
    Calculates support reactions for beams under various loading conditions.
    Uses static equilibrium: ΣF = 0, ΣM = 0
    """
    
    def __init__(self, beam):
        """Initialize solver with beam model."""
        self.beam = beam
        self._reactions = np.array([0.0, 0.0, 0.0])  # [left_vertical, horizontal, right_vertical]
        
    def solve(self):
        """
        Compute total reactions by summing individual load contributions.
        Returns array of [left_vertical, horizontal, right_vertical]
        """
        # Process uniform loads
        for load in self.beam._uniform_loads:
            left_v, right_v = self._uniform_load_reactions(load)
            self._reactions[0] += left_v
            self._reactions[2] += right_v
            
        # Process point forces
        for load in self.beam._force_loads:
            left_v, right_v, horizontal = self._force_load_reactions(load)
            self._reactions[0] += left_v
            self._reactions[1] += horizontal
            self._reactions[2] += right_v
            
        # Process moments
        for moment in self.beam._moment_loads:
            left_v, right_v = self._moment_reactions(moment)
            self._reactions[0] += left_v
            self._reactions[2] += right_v
            
        # Process tapered loads
        for load in self.beam._tapered_loads:
            left_v, right_v = self._tapered_load_reactions(load)
            self._reactions[0] += left_v
            self._reactions[2] += right_v
            
        return self._reactions
    
    def _force_load_reactions(self, load):
        """Calculate reactions for a point force."""
        moment_arm = self.beam.left_support - load.position
        moment_about_left = load.vertical_component * moment_arm
        support_span = self.beam.right_support - self.beam.left_support
        
        right_reaction = moment_about_left / support_span
        left_reaction = -load.vertical_component - right_reaction
        horizontal_reaction = -load.horizontal_component
        
        return left_reaction, right_reaction, horizontal_reaction
    
    def _uniform_load_reactions(self, load):
        """Calculate reactions for a uniformly distributed load."""
        load_length = load.end_position - load.start_position
        total_force = load.intensity * load_length
        centroid = load.start_position + 0.5 * load_length
        
        moment_arm = self.beam.left_support - centroid
        moment_about_left = total_force * moment_arm
        support_span = self.beam.right_support - self.beam.left_support
        
        right_reaction = moment_about_left / support_span
        left_reaction = -total_force - right_reaction
        
        return left_reaction, right_reaction
    
    def _moment_reactions(self, moment):
        """Calculate reactions for a point moment."""
        support_span = self.beam.right_support - self.beam.left_support
        right_reaction = moment.magnitude / support_span
        left_reaction = -right_reaction
        
        return left_reaction, right_reaction
    
    def _tapered_load_reactions(self, load):
        """Calculate reactions for a linearly varying load."""
        segment_length = load.end_position - load.start_position
        
        # Determine resultant force location based on load shape
        if abs(load.start_intensity) > 0:
            # Triangle with peak at start
            resultant_force = 0.5 * load.start_intensity * segment_length
            resultant_position = load.start_position + (1/3) * segment_length
        else:
            # Triangle with peak at end
            resultant_force = 0.5 * load.end_intensity * segment_length
            resultant_position = load.start_position + (2/3) * segment_length
        
        moment_arm = self.beam.left_support - resultant_position
        moment_about_left = resultant_force * moment_arm
        support_span = self.beam.right_support - self.beam.left_support
        
        right_reaction = moment_about_left / support_span
        left_reaction = -resultant_force - right_reaction
        
        return left_reaction, right_reaction