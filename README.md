# Flood Response Coordination Networks in Bangladesh

This repository documents two coordination networks from one humanitarian responder during the August 2024 floods in eastern Bangladesh. The emergency roster covers search and rescue, evacuation, and relief. The rehabilitation roster covers reconstruction and recovery. The data were collected as part of a Network Science course project.

## Datasets

| Response phase | Team roster | Directed hand-offs | Gephi project | Teams | Unique directed hand-offs between teams |
| --- | --- | --- | --- | ---: | ---: |
| Emergency | [node.csv](EmegencyTeam/node.csv) | [edge.csv](EmegencyTeam/edge.csv) | [Graphi.gephi](EmegencyTeam/Graphi.gephi) | 13 | 44 |
| Rehabilitation | [node.csv](RehabilitationTeam/node.csv) | [edge.csv](RehabilitationTeam/edge.csv) | [Graphi.gephi](RehabilitationTeam/Graphi.gephi) | 18 | 79 |

The emergency directory is named `EmegencyTeam/` in this repository. The rehabilitation edge list has 81 rows, including two self-loops. The table counts distinct hand-offs between different teams.

## Data fields

| File | Column | Meaning |
| --- | --- | --- |
| `node.csv` | `id` | Team identifier within the roster |
| `node.csv` | `label` | Team name or functional role |
| `edge.csv` | `Source` | ID of the team that initiates a hand-off |
| `edge.csv` | `Target` | ID of the team that receives the hand-off |

Each edge records a standing arrangement for transferring work, funds, goods, or information. A reverse hand-off appears as its own row when recorded. The lists describe the coordination structure. They contain no timestamps or volumes for individual transfers.

The rehabilitation roster includes five additional units: Volunteer Collection, Social Media, Information Collection, Information Validation, and the Rehabilitation Team. The full team names and IDs are in the node lists.

## Visualise the networks

Open either Gephi project linked above to explore the saved network. To build a fresh graph from the CSVs, import `node.csv` as the node table and `edge.csv` as a directed edge table in the same workspace. Use `id` to match each endpoint to a node. The two dataset folders also contain GML exports.

## Maintainer and licence

Maintained by [Rahul Drabit Chowdhury](https://github.com/Rahuldrabit). See the [MIT licence](LICENSE).
