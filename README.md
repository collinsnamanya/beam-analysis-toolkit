# Structural Beam Analysis Toolkit

A Python package for analyzing shear force and bending moment distributions in statically determinate beams that are simply supported. This toolkit provides accurate calculations, interactive visualizations and support for multiple load types.

## Table of Contents
- [Features](#features)
- [Installation](#installation)
- [Quick Start Guide](#quick-start-guide)
- [Detailed Usage](#detailed-usage)
  - [Creating a Beam](#1-creating-a-beam)
  - [Adding Loads](#2-adding-loads)
  - [Running Analysis](#3-running-analysis)
  - [Viewing Results](#4-viewing-results)
- [Load Types Explained](#load-types-explained)
- [Examples](#examples)
- [Understanding the Output](#understanding-the-output)
- [Troubleshooting](#troubleshooting)
- [API Reference](#api-reference)


## Features
- **Comprehensive Load Support**:
  - Point forces (vertical and horizontal components)
  - Point moments (concentrated moments)
  - Uniformly distributed loads (UDL)
  - Linearly varying (tapered) loads
- **High-Precision Analysis**: Default 10,000 analysis points for smooth diagrams
- **Interactive Visualizations**: Plotly powered shear and moment diagrams
- **Superposition Method**: Handles multiple loads of different types simultaneously
- **Formatted Output**: Clear display of support reactions

## Installation

### Prerequisites
- Python 3.6 or higher
- pip package manager

### Step 1: Clone the Repository
```bash
git clone https://github.com/collinsnamanya/beam-analysis-toolkit.git
cd beam-analysis-toolkit
```
### Step 2: Install Dependencies

```python
pip install numpy plotly
```
## Quick Start Guide

Here's a minimal example to get you started:
```python
from modules import BeamStructure, DiagramPlotter

# 1. Create a 10m beam with supports at 2m and 8m
beam = BeamStructure(
    total_length=10.0,
    left_support_pos=2.0,
    right_support_pos=8.0
)

# 2. Add a 50kN point load at the free end
beam.add_force(position=10.0, vertical=-50.0)

# 3. Run the analysis
reactions, shear, moment = beam.run_analysis()

# 4. View and visualize results
plotter = DiagramPlotter(beam)
plotter.print_support_reactions()
plotter.plot_shear_diagram()   # Opens shear.html in browser
plotter.plot_moment_diagram()   # Opens moment.html in browser
```
## Detailed Usage

### 1. Creating a Beam
The `BeamStructure` class requires three parameters:
```python
beam = BeamStructure(
    total_length: float,      # Total beam length (meters)
    left_support_pos: float,  # Distance from left end to left support (meters)
    right_support_pos: float  # Distance from left end to right support (meters)
)
```
**Important Notes:**

-   Supports can be at any position along the beam
-   The beam can have overhangs on either side
-   Supports are assumed to be simple (pin/roller) supports

**Example Configurations:**
```python
# Simply supported beam (supports at ends)
beam1 = BeamStructure(10.0, 0.0, 10.0)

# Beam with left overhang
beam2 = BeamStructure(12.0, 2.0, 10.0)  # 2m overhang on left

# Beam with right overhang
beam3 = BeamStructure(12.0, 0.0, 8.0)   # 4m overhang on right

# Beam with both overhangs
beam4 = BeamStructure(15.0, 3.0, 12.0)  # 3m left, 3m right overhang
```
### 2. Adding Loads
#### Point Force (`add_force`)
```python
# Vertical force only (downward negative)
beam.add_force(position=5.0, vertical=-30.0)     # 30kN downward at x=5m
beam.add_force(position=3.0, vertical=15.0)      # 15kN upward at x=3m

# With horizontal component
beam.add_force(position=7.0, vertical=-20.0, horizontal=5.0)  # 20kN down, 5kN right
```
#### Point Moment (`add_moment`)
```python
# Clockwise moment (negative) or counter-clockwise (positive)
beam.add_moment(position=4.0, magnitude=-50.0)   # 50kN·m clockwise at x=4m
beam.add_moment(position=6.0, magnitude=75.0)    # 75kN·m counter-clockwise at x=6m
```
#### Uniform Load (`add_uniform_load`)
```python
# Uniformly distributed load over a segment
beam.add_uniform_load(
    start=2.0,           # Start position (meters)
    end=8.0,             # End position (meters)
    intensity=-20.0       # Intensity (kN/m), negative for downward
)

# Multiple UDLs can overlap
beam.add_uniform_load(start=0.0, end=5.0, intensity=-15.0)
beam.add_uniform_load(start=3.0, end=10.0, intensity=-10.0)  # Overlaps with first
```
#### Tapered Load (`add_tapered_load`)
```python
# Linearly varying load
beam.add_tapered_load(
    start=0.0,           # Start position
    end=6.0,             # End position
    start_intensity=-10.0, # Intensity at start (kN/m)
    end_intensity=-30.0    # Intensity at end (kN/m)
)

# Increasing load (0 to -25 kN/m over 4m)
beam.add_tapered_load(
    start=2.0, end=6.0,
    start_intensity=0.0,
    end_intensity=-25.0
)

# Decreasing load (-30 to -10 kN/m over 5m)
beam.add_tapered_load(
    start=3.0, end=8.0,
    start_intensity=-30.0,
    end_intensity=-10.0
)
```
### 3. Running Analysis
```python
# Method 1: Get all results at once
reactions, shear_curves, moment_curves = beam.run_analysis()

# Method 2: Run analysis and access results later
beam.run_analysis()
print(f"Left support reaction: {beam.support_forces[0]:.2f} kN")

# Clear all loads and results
beam.clear_loads()
```
### 4. Viewing Results
#### Print Support Reactions
```python
plotter = DiagramPlotter(beam)
plotter.print_support_reactions()
```
Output:
```text
==================================================
SUPPORT REACTION ANALYSIS RESULTS
==================================================
Left Support Vertical Reaction:     45.23 kN
Right Support Vertical Reaction:    64.77 kN
Horizontal Reaction:                 0.00 kN
==================================================
```
#### Generate Shear Force Diagram and Bending Moment Diagram
```python
plotter.plot_shear_diagram()  # Creates 'shear.html' and opens in browser
plotter.plot_moment_diagram()  # Creates 'moment.html' and opens in browser
```
## Load Types Explained

### Sign Conventions
-   **Forces**: Downward forces are **negative**, upward are **positive**
-   **Moments**: Clockwise moments are **negative**, counter-clockwise are **positive**
-   **UDL Intensity**: Downward loads are **negative**, upward are **positive**
-   **Reactions**: Upward reactions are **positive** (displayed as positive numbers)

### Load Combination Examples
**Example 1: Simple Supported Beam with Point Load**
```python
beam = BeamStructure(8.0, 0.0, 8.0)
beam.add_force(position=4.0, vertical=-100.0)  # 100kN at center
beam.run_analysis()
```
**Example 2: Beam with UDL and Point Load**
```python
beam = BeamStructure(10.0, 2.0, 8.0)
beam.add_uniform_load(start=2.0, end=8.0, intensity=-20.0)  # UDL over supported span
beam.add_force(position=10.0, vertical=-50.0)               # Point load at free end
beam.run_analysis()
```
**Example 3: Complex Loading**
```python
beam = BeamStructure(12.0, 1.0, 9.0)

# Multiple load types
beam.add_uniform_load(start=1.0, end=5.0, intensity=-15.0)   # UDL on left span
beam.add_tapered_load(start=5.0, end=9.0,                    # Triangular load
                     start_intensity=-10.0, end_intensity=-25.0)
beam.add_force(position=12.0, vertical=-40.0)                # Point at free end
beam.add_moment(position=3.0, magnitude=60.0)                # Point moment

reactions, shear, moment = beam.run_analysis()
```
## Understanding the Output

### Support Reactions Array

The `support_forces` attribute returns a NumPy array:
-   `support_forces[0]`: Left support vertical reaction (kN)
-   `support_forces[1]`: Horizontal reaction (kN)
-   `support_forces[2]`: Right support vertical reaction (kN)
    

### Shear and Moment Curves

The `shear_curve` and `moment_curve` attributes are 2D NumPy arrays:
-   Each row represents one load case
-   Each column represents a position along the beam
-   Total shear/moment = sum of all rows

### Analysis Points

By default, the beam is divided into 10,000 points for analysis. You can modify this:
```python
# Change resolution (before running analysis)
beam._analysis_points = 20000  # Double the resolution
beam._step_size = beam.total_length / beam._analysis_points
beam.position_array = np.arange(0, beam.total_length + beam._step_size, beam._step_size)
```
## Examples

### Example 1: Cantilever Beam Analysis
```python
from modules import BeamStructure, DiagramPlotter

# Cantilever beam (right support only, left at 0)
beam = BeamStructure(5.0, 0.0, 5.0)

# Add loads
beam.add_uniform_load(start=0.0, end=5.0, intensity=-10.0)  # UDL entire length
beam.add_force(position=5.0, vertical=-20.0)                # Point at free end

# Analyze
reactions, shear, moment = beam.run_analysis()

# Display results
plotter = DiagramPlotter(beam)
plotter.print_support_reactions()
plotter.plot_shear_diagram()
plotter.plot_moment_diagram()
```
### Example 2: Bridge Girder Analysis
```python
# 30m bridge with supports at 5m and 25m
bridge = BeamStructure(30.0, 5.0, 25.0)

# Self-weight (UDL)
bridge.add_uniform_load(start=0.0, end=30.0, intensity=-15.0)

# Truck loads (point loads)
bridge.add_force(position=10.0, vertical=-80.0)
bridge.add_force(position=14.0, vertical=-80.0)
bridge.add_force(position=18.0, vertical=-80.0)

# Wind load (horizontal)
bridge.add_force(position=15.0, horizontal=50.0)

# Analyze
bridge.run_analysis()
```
### Example 3: Moment Diagram Verification
```python
# Verify maximum moment in simply supported beam with UDL
beam = BeamStructure(10.0, 0.0, 10.0)
beam.add_uniform_load(start=0.0, end=10.0, intensity=-20.0)

beam.run_analysis()
plotter = DiagramPlotter(beam)

# Expected max moment = wL²/8 = 20 * 100 / 8 = 250 kN·m
max_moment = -np.min(np.sum(beam.moment_curve, axis=0))  # Note the negative sign
print(f"Maximum moment: {max_moment:.2f} kN·m")
```
## Troubleshooting

### Common Issues and Solutions

1.  **"No analysis results available" Error**
```python
# Wrong:
plotter = DiagramPlotter(beam)
plotter.plot_shear_diagram()  # Error!

# Correct:
beam.run_analysis()  # Run analysis first
plotter.plot_shear_diagram()
```
1.  **Unexpected Reaction Signs**
    
    -   Remember: downward loads are negative
    -   Upward reactions are positive in output
    -   Check your sign conventions
        
2.  **Diagrams Not Showing**
    
    -   Ensure Plotly is installed: `pip install plotly`
    -   Check if HTML files are being created in your working directory
    -   Try using a different browser
        
3.  **Incorrect Moment Values**
    
    -   The toolkit uses the standard sign convention (sagging moment = positive)
    -   Access raw values via `beam/moment_curve` if needed
## API Reference

### BeamStructure Class
### API Reference

#### BeamStructure Class

| Method | Parameters | Description |
| :--- | :--- | :--- |
| `__init__` | `total_length`, `left_support_pos`, `right_support_pos` | Create new beam |
| `add_force` | `position`, `vertical=0`, `horizontal=0` | Add point force|
| `add_moment` | `position`, `magnitude` | Add point moment |
| `add_uniform_load` | `start`, `end`, `intensity` | Add UDL |
| `add_tapered_load` | `start`, `end`, `start_intensity`, `end_intensity` | Add varying load |
| `run_analysis` | None | Perform analysis |
| `clear_loads` | None | Reset beam |
### Properties
| Property | Description |
| :--- | :--- |
| `total_length` | Beam length |
| `left_support` | Left support position |
| `right_support` | Right support position |
| `support_forces` | Array of reactions [left, horizontal, right] |
| `shear_curve` | 2D array of shear force contributions |
| `moment_curve` | 2D array of moment contributions |
| `has_results` | Boolean indicating if analysis complete |
### DiagramPlotter Class

| Method | Description |
| :--- | :--- |
| `print_support_reactions()` | Display formatted reaction values |
| `plot_shear_diagram()` | Generate interactive shear diagram |
| `plot_moment_diagram()` | Generate interactive moment diagram |

---

## Support

For issues, questions, or contributions, please:

1.  Check the troubleshooting section  
2.  Open an issue on GitHub
----------
## Author

**Namanya Collins** -   [GitHub Profile](https://github.com/collinsnamanya)

If you have any questions or feedback, feel free to reach out:
- GitHub: [@collinsnamanya](https://github.com/collinsnamanya)
- Email: collinsnamanya2015@gmail.com

---

**Happy Analyzing!** 🏗️