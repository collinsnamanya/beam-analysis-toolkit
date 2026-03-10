#!/usr/bin/env python3
"""
Main execution script for beam structural analysis.
Demonstrates usage of the structural analysis toolkit.
"""

from modules import BeamStructure, DiagramPlotter


def run_analysis():
    """
    Configure and analyze a sample beam structure.
    """
    print("\n" + "=" * 60)
    print("STRUCTURAL BEAM ANALYSIS SYSTEM")
    print("=" * 60)
    
    # Define beam geometry
    beam_length = 11.0          # meters
    left_support_pos = 0.0       # meters from left end
    right_support_pos = 8.0      # meters from left end
    
    # Create beam model
    beam = BeamStructure(beam_length, left_support_pos, right_support_pos)
    
    # Apply loading conditions
    print("\nLoading Configuration:")
    print("-" * 40)
    
    # Point load at free end
    beam.add_force(position=11.0, vertical=-20.0)
    print("  • Point Load: 20 kN downward at x = 11.0m")
    
    # End moment
    beam.add_moment(position=11.0, magnitude=150.0)
    print("  • Point Moment: 150 kN·m at x = 11.0m")
    
    # Distributed load over supported span
    beam.add_uniform_load(start=0.0, end=8.0, intensity=-40.0)
    print("  • Uniform Load: 40 kN/m downward from x = 0.0m to 8.0m")
    
    # Perform structural analysis
    print("\n" + "Running Analysis...", end="")
    reactions, shear, moment = beam.run_analysis()
    print(" Complete!")
    
    # Display and visualize results
    plotter = DiagramPlotter(beam)
    plotter.print_support_reactions()
    plotter.plot_shear_diagram()
    plotter.plot_moment_diagram()
    
    return beam


if __name__ == "__main__":
    run_analysis()