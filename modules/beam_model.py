"""
Core beam model for structural analysis.
Handles beam geometry, support locations, and load management.
"""
import numpy as np
from .load_definitions import ForceLoad, MomentLoad, UniformLoad, TaperedLoad
from .internal_forces import InternalForceAnalyzer
from .support_reactions import SupportReactionSolver


class BeamStructure:
    """
    Represents a structural beam with supports and loading conditions.
    Provides methods for analysis and result extraction.
    """
    
    def __init__(self, total_length: float, left_support_pos: float, right_support_pos: float):
        """
        Initialize a new beam structure.
        
        Args:
            total_length: Overall beam length
            left_support_pos: Position of left support from beam start
            right_support_pos: Position of right support from beam start
        """
        self.total_length = total_length
        self.left_support = left_support_pos
        self.right_support = right_support_pos
        
        # Analysis grid configuration
        self._analysis_points = 10000
        self._step_size = total_length / self._analysis_points
        self.position_array = np.arange(0, total_length + self._step_size, self._step_size)
        
        # Load storage
        self._force_loads = []      # Point forces
        self._moment_loads = []      # Point moments
        self._uniform_loads = []     # UDLs
        self._tapered_loads = []     # Linearly varying loads
        
        # Analysis results
        self.support_forces = None
        self.shear_curve = None
        self.moment_curve = None
        
    def add_force(self, position: float, horizontal: float = 0, vertical: float = 0):
        """Add a point force at specified position."""
        self._force_loads.append(ForceLoad(position, horizontal, vertical))
        
    def add_moment(self, position: float, magnitude: float):
        """Add a point moment at specified position."""
        self._moment_loads.append(MomentLoad(position, magnitude))
        
    def add_uniform_load(self, start: float, end: float, intensity: float):
        """Add a uniformly distributed load between start and end."""
        self._uniform_loads.append(UniformLoad(start, end, intensity))
        
    def add_tapered_load(self, start: float, end: float, start_intensity: float, end_intensity: float):
        """Add a linearly varying distributed load."""
        self._tapered_loads.append(TaperedLoad(start, end, start_intensity, end_intensity))
        
    def run_analysis(self):
        """
        Perform complete structural analysis:
        1. Calculate support reactions
        2. Compute shear force distribution
        3. Compute bending moment distribution
        """
        # Solve for reactions
        reaction_solver = SupportReactionSolver(self)
        self.support_forces = reaction_solver.solve()
        
        # Analyze internal forces
        force_analyzer = InternalForceAnalyzer(self)
        self.shear_curve, self.moment_curve = force_analyzer.analyze()
        
        return self.support_forces, self.shear_curve, self.moment_curve
    
    def clear_loads(self):
        """Remove all loads and reset analysis results."""
        self._force_loads.clear()
        self._moment_loads.clear()
        self._uniform_loads.clear()
        self._tapered_loads.clear()
        self.support_forces = None
        self.shear_curve = None
        self.moment_curve = None
    
    @property
    def has_results(self):
        """Check if analysis has been performed."""
        return self.support_forces is not None