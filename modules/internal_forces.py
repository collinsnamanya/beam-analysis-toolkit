"""
Internal force analysis for shear force and bending moment distributions.
Ugs incremental integration method along beam length.
"""
import numpy as np


class InternalForceAnalyzer:
    """
    Computes shear force and bending moment diagrams by integrating
    load effects along the beam length.
    """
    
    def __init__(self, beam):
        """Initialize analyzer with beam model."""
        self.beam = beam
        self._shear_curves = np.empty([0, len(beam.position_array)])
        self._moment_curves = np.empty([0, len(beam.position_array)])
        
    def analyze(self):
        """
        Generate complete shear and moment diagrams by analyzing
        each load case independently and superimposing results.
        """
        # Analyze point forces
        for idx, load in enumerate(self.beam._force_loads):
            shear, moment = self._analyze_force_load(load, idx)
            self._shear_curves = np.append(self._shear_curves, [shear], axis=0)
            self._moment_curves = np.append(self._moment_curves, [moment], axis=0)
            
        # Analyze uniform loads
        for idx, load in enumerate(self.beam._uniform_loads):
            shear, moment = self._analyze_uniform_load(load, idx)
            self._shear_curves = np.append(self._shear_curves, [shear], axis=0)
            self._moment_curves = np.append(self._moment_curves, [moment], axis=0)
            
        # Analyze moments
        for idx, moment_load in enumerate(self.beam._moment_loads):
            shear, moment = self._analyze_moment_load(moment_load, idx)
            self._shear_curves = np.append(self._shear_curves, [shear], axis=0)
            self._moment_curves = np.append(self._moment_curves, [moment], axis=0)
            
        # Analyze tapered loads
        for idx, load in enumerate(self.beam._tapered_loads):
            shear, moment = self._analyze_tapered_load(load, idx)
            self._shear_curves = np.append(self._shear_curves, [shear], axis=0)
            self._moment_curves = np.append(self._moment_curves, [moment], axis=0)
            
        return self._shear_curves, self._moment_curves
    
    def _get_reactions_for_load(self, load_type, load_obj):
        """Helper to get reactions for a specific load case."""
        from .support_reactions import SupportReactionSolver
        temp_solver = SupportReactionSolver(self.beam)
        
        if load_type == 'force':
            return temp_solver._force_load_reactions(load_obj)
        elif load_type == 'uniform':
            return temp_solver._uniform_load_reactions(load_obj)
        elif load_type == 'moment':
            return temp_solver._moment_reactions(load_obj)
        elif load_type == 'tapered':
            return temp_solver._tapered_load_reactions(load_obj)
    
    def _analyze_force_load(self, load, index):
        """Compute shear and moment for a point force."""
        left_r, right_r, _ = self._get_reactions_for_load('force', load)
        
        shear_profile = np.zeros(len(self.beam.position_array))
        moment_profile = np.zeros(len(self.beam.position_array))
        
        for i, pos in enumerate(self.beam.position_array):
            cumulative_shear = 0
            cumulative_moment = 0
            
            if pos > self.beam.left_support:
                cumulative_shear += left_r
                cumulative_moment -= left_r * (pos - self.beam.left_support)
                
            if pos > self.beam.right_support:
                cumulative_shear += right_r
                cumulative_moment -= right_r * (pos - self.beam.right_support)
                
            if pos > load.position:
                cumulative_shear += load.vertical_component
                cumulative_moment -= load.vertical_component * (pos - load.position)
                
            shear_profile[i] = cumulative_shear
            moment_profile[i] = cumulative_moment
            
        return shear_profile, moment_profile
    
    def _analyze_uniform_load(self, load, index):
        """Compute shear and moment for a uniform load."""
        left_r, right_r = self._get_reactions_for_load('uniform', load)
        
        shear_profile = np.zeros(len(self.beam.position_array))
        moment_profile = np.zeros(len(self.beam.position_array))
        
        for i, pos in enumerate(self.beam.position_array):
            cumulative_shear = 0
            cumulative_moment = 0
            
            if pos > self.beam.left_support:
                cumulative_shear += left_r
                cumulative_moment -= left_r * (pos - self.beam.left_support)
                
            if pos > self.beam.right_support:
                cumulative_shear += right_r
                cumulative_moment -= right_r * (pos - self.beam.right_support)
                
            if pos > load.start_position and pos <= load.end_position:
                loaded_length = pos - load.start_position
                cumulative_shear += load.intensity * loaded_length
                cumulative_moment -= load.intensity * loaded_length * 0.5 * loaded_length
            elif pos > load.end_position:
                total_load = load.intensity * (load.end_position - load.start_position)
                centroid_offset = pos - load.start_position - 0.5 * (load.end_position - load.start_position)
                cumulative_shear += total_load
                cumulative_moment -= total_load * centroid_offset
                
            shear_profile[i] = cumulative_shear
            moment_profile[i] = cumulative_moment
            
        return shear_profile, moment_profile
    
    def _analyze_moment_load(self, moment_load, index):
        """Compute shear and moment for a point moment."""
        left_r, right_r = self._get_reactions_for_load('moment', moment_load)
        
        shear_profile = np.zeros(len(self.beam.position_array))
        moment_profile = np.zeros(len(self.beam.position_array))
        
        for i, pos in enumerate(self.beam.position_array):
            cumulative_shear = 0
            cumulative_moment = 0
            
            if pos > self.beam.left_support:
                cumulative_shear += left_r
                cumulative_moment -= left_r * (pos - self.beam.left_support)
                
            if pos > self.beam.right_support:
                cumulative_shear += right_r
                cumulative_moment -= right_r * (pos - self.beam.right_support)
                
            if pos > moment_load.position:
                cumulative_moment -= moment_load.magnitude
                
            shear_profile[i] = cumulative_shear
            moment_profile[i] = cumulative_moment
            
        return shear_profile, moment_profile
    
    def _analyze_tapered_load(self, load, index):
        """Compute shear and moment for a linearly varying load."""
        left_r, right_r = self._get_reactions_for_load('tapered', load)
        
        shear_profile = np.zeros(len(self.beam.position_array))
        moment_profile = np.zeros(len(self.beam.position_array))
        
        segment_length = load.end_position - load.start_position
        
        for i, pos in enumerate(self.beam.position_array):
            cumulative_shear = 0
            cumulative_moment = 0
            
            if pos > self.beam.left_support:
                cumulative_shear += left_r
                cumulative_moment -= left_r * (pos - self.beam.left_support)
                
            if pos > self.beam.right_support:
                cumulative_shear += right_r
                cumulative_moment -= right_r * (pos - self.beam.right_support)
                
            if pos > load.start_position and pos <= load.end_position:
                offset = pos - load.start_position
                
                if abs(load.start_intensity) > 0:
                    # Decreasing load case
                    current_intensity = load.start_intensity - offset * (load.start_intensity / segment_length)
                    force1 = 0.5 * offset * (load.start_intensity - current_intensity)
                    force2 = offset * current_intensity
                    cumulative_shear += force1 + force2
                    cumulative_moment -= force1 * (2/3) * offset + force2 * (offset / 2)
                else:
                    # Increasing load case
                    current_intensity = load.end_intensity * (offset / segment_length)
                    resultant = 0.5 * offset * current_intensity
                    cumulative_shear += resultant
                    cumulative_moment -= resultant * (offset / 3)
                    
            elif pos > load.end_position:
                if abs(load.start_intensity) > 0:
                    resultant = 0.5 * load.start_intensity * segment_length
                    centroid = load.start_position + (1/3) * segment_length
                else:
                    resultant = 0.5 * load.end_intensity * segment_length
                    centroid = load.start_position + (2/3) * segment_length
                    
                cumulative_shear += resultant
                cumulative_moment -= resultant * (pos - centroid)
                
            shear_profile[i] = cumulative_shear
            moment_profile[i] = cumulative_moment
            
        return shear_profile, moment_profile