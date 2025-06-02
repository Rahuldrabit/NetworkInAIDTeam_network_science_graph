# Humanitarian Team Network Science Project

This repository contains the code, data, and resources for a Masters-level project in Network Science focused on analyzing and representing the social networks of humanitarian teams (Emergency and Rehabilitation teams). The main goal is to model team interactions as networks, process data from CSV files, and export the networks in graph formats suitable for analysis and visualization.

## Project Structure

- **EmegencyTeam/**  
  Directory for Emergency Team data (CSV files describing relationships between team members).

- **RehabilitationTeam/**  
  Directory for Rehabilitation Team data (CSV files for another humanitarian team).

- **csv2gml.py**  
  Python script to convert CSV edge lists into GML graph files.

- **csv2gml.ipynb**  
  Jupyter notebook for interactive data processing, graph creation, and export.

- **LICENSE**  
  Project license file.

## What This Project Does

- **Loads CSV Data:**  
  Reads edge lists describing connections (collaborations, communication, etc.) between team members.

- **Builds Network Graphs:**  
  Converts the edge lists into network graphs using Python and NetworkX.

- **Exports to GML:**  
  Saves the resulting network graphs in [GML](https://en.wikipedia.org/wiki/Graph_Modelling_Language) (Graph Modelling Language) format for use in analysis or with visualization tools.

- **Prepares Clean Edge Lists:**  
  Cleans and re-formats the data as needed for consistent analysis.

## About the Graphs

- **Nodes:**  
  Represent individuals or units within humanitarian teams.

- **Edges:**  
  Represent relationships, collaborations, or communications between individuals.

- **Graph Type:**  
  Undirected, unweighted (unless otherwise specified).

- **Typical Use Cases:**  
  - Analyzing team structure and connectivity.
  - Identifying key members or bottlenecks.
  - Visualizing collaboration patterns.

## Example: Emergency Team Graph (GML Format)

```gml
graph [
  node [
    id 0
    label "1"
  ]
  node [
    id 1
    label "2"
  ]
  ...
  edge [
    source 0
    target 1
  ]
  edge [
    source 1
    target 2
  ]
  ...
]
```

## Example: Edge List CSV

| Source | Target |
|--------|--------|
|   1    |   2    |
|   2    |   3    |
|   2    |   4    |
|  ...   |  ...   |

## How To Use

1. **Prepare your CSV files** in the appropriate team directory (`EmegencyTeam/` or `RehabilitationTeam/`). The CSV should have columns named `Source` and `Target`.

2. **Convert to GML:**
    - To use the **Python script**:
      ```bash
      python csv2gml.py
      ```
    - Or, open and run the **Jupyter notebook** `csv2gml.ipynb` for step-by-step processing.

3. **Analyze or visualize** the generated GML files using your preferred network analysis tools (e.g., Gephi, NetworkX).

## Requirements

- Python 3.x
- pandas
- networkx
- (Jupyter Notebook for interactive use)

Install requirements with:
```bash
pip install pandas networkx
```

## License

MIT

## Author

Rahuldrabit

---

*This repository is part of a Masters project in Network Science, modeling the structure and relationships within humanitarian response teams.*
