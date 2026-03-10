"""
Visualization module for structural analysis results.
Creates interactive plots using Plotly.
"""
import numpy as np
import plotly.graph_objects as go
import plotly.offline as py


class DiagramPlotter:
    """
    Handles visualization of shear force and bending moment diagrams.
    Provides methods for both interactive and static plotting.
    """
    
    def __init__(self, beam):
        """Initialize plotter with analyzed beam."""
        self.beam = beam
        self._color_scheme = {
            'shear': '#2E86AB',      # Blue
            'moment': '#A23B72',      # Purple
            'baseline': '#000000'     # Black
        }
        
    def _validate_analysis(self):
        """Ensure analysis has been performed before plotting."""
        if not self.beam.has_results:
            raise RuntimeError("Cannot plot: No analysis results available. Run run_analysis() first.")
    
    def _create_baseline(self):
        """Create baseline axis for reference."""
        return go.Scatter(
            x=[0, self.beam.total_length],
            y=[0, 0],
            mode='lines',
            line=dict(color=self._color_scheme['baseline'], width=1),
            showlegend=False,
            hoverinfo='none'
        )
    
    def plot_shear_diagram(self):
        """
        Generate interactive shear force diagram.
        """
        self._validate_analysis()
        
        # Configure layout
        layout = go.Layout(
            title={
                'text': 'Shear Force Distribution',
                'y': 0.92,
                'x': 0.5,
                'xanchor': 'center',
                'yanchor': 'top',
                'font': {'size': 16}
            },
            xaxis={
                'title': 'Position Along Beam (m)',
                'range': [-1, self.beam.total_length + 1],
                'gridcolor': '#E8E8E8'
            },
            yaxis={
                'title': 'Shear Force (kN)',
                'gridcolor': '#E8E8E8'
            },
            plot_bgcolor='white',
            paper_bgcolor='white',
            showlegend=False,
            hovermode='x unified'
        )
        
        # Create shear force curve
        shear_curve = go.Scatter(
            x=self.beam.position_array,
            y=np.sum(self.beam.shear_curve, axis=0),
            mode='lines',
            name='Shear Force',
            fill='tozeroy',
            line=dict(color=self._color_scheme['shear'], width=2),
            fillcolor=f'rgba{tuple(int(self._color_scheme["shear"].lstrip("#")[i:i+2], 16) for i in (0, 2, 4)) + (0.1,)}'
        )
        
        # Combine and display
        fig = go.Figure(data=[shear_curve, self._create_baseline()], layout=layout)
        py.plot(fig,filename= 'shear.html')
        
    def plot_moment_diagram(self):
        """
        Generate interactive bending moment diagram.
        """
        self._validate_analysis()
        
        # Configure layout
        layout = go.Layout(
            title={
                'text': 'Bending Moment Distribution',
                'y': 0.92,
                'x': 0.5,
                'xanchor': 'center',
                'yanchor': 'top',
                'font': {'size': 16}
            },
            xaxis={
                'title': 'Position Along Beam (m)',
                'range': [-1, self.beam.total_length + 1],
                'gridcolor': '#E8E8E8'
            },
            yaxis={
                'title': 'Bending Moment (kN·m)',
                'autorange': 'reversed',
                'gridcolor': '#E8E8E8'
            },
            plot_bgcolor='white',
            paper_bgcolor='white',
            showlegend=False,
            hovermode='x unified'
        )
        
        # Create moment curve (negative for sagging convention)
        moment_curve = go.Scatter(
            x=self.beam.position_array,
            y=-np.sum(self.beam.moment_curve, axis=0),
            mode='lines',
            name='Bending Moment',
            fill='tozeroy',
            line=dict(color=self._color_scheme['moment'], width=2),
            fillcolor=f'rgba{tuple(int(self._color_scheme["moment"].lstrip("#")[i:i+2], 16) for i in (0, 2, 4)) + (0.1,)}'
        )
        
        # Combine and display
        fig = go.Figure(data=[moment_curve, self._create_baseline()], layout=layout)
        py.plot(fig,filename= 'moment.html')
    
    def print_support_reactions(self):
        """
        Display calculated support reactions in formatted output.
        """
        self._validate_analysis()
        
        print("\n" + "=" * 50)
        print("SUPPORT REACTION ANALYSIS RESULTS")
        print("=" * 50)
        print(f"Left Support Vertical Reaction:  {self.beam.support_forces[0]:>8.2f} kN")
        print(f"Right Support Vertical Reaction: {self.beam.support_forces[2]:>8.2f} kN")
        print(f"Horizontal Reaction:             {self.beam.support_forces[1]:>8.2f} kN")
        print("=" * 50 + "\n")