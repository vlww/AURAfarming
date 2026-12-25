# AURAfarming

Smart farming dashboard that uses computer vision to detect crop pests and disease, tracks soil health, and explains each result with a plant knowledge graph. Try it online or run it locally

[![Pitch Presentation](https://shields.io)](https://www.youtube.com/watch?v=bJGNi01e4lU)<br>
[Project Plan](https://drive.google.com/file/d/1OC4DmfbKcseiF5CU-5XvMRemJ9M-VzKU/view?usp=sharing)

**Live demo:** https://aurafarming-demo.vercel.app

## Plant graph
The **Plant graph** page links every scan to the crops, diseases, pests, growing conditions and next steps around it. It shows why a problem may be there, what to do about it and which other crops could catch it.

- Built with [Graphify](https://github.com/Graphify-Labs/graphify) (Apache-2.0). `plant_graph.py` combines the sourced facts in `plant_knowledge.json` with your saved scans.
- Sourced facts and scans are marked `EXTRACTED`. Links guessed from the soil reading are marked `INFERRED`. Soil readings are still simulated.
- On your computer, scan results are saved in `data/scans.db`. Delete that file to clear your history. Photos are never saved.
- After a scan, you can query the same graph from the terminal:

```bash
graphify path "Wet leaves and high humidity" "Potato" --graph data/graphify-out/graph.json
```

Run the tests with `python -m unittest discover tests`.

## Hosting on Vercel
The app deploys to Vercel as it is. `vercel.json` holds the settings.

To publish a new version, run this in the project folder and pick the `aurafarming-demo` project:

```bash
npx vercel --prod
```

On Vercel, each visitor's recent scans are kept in their own browser cookie, so visitors can't see each other's results. The first visit after a quiet period is slower while the server starts.

## Models
Both models run on ONNX Runtime, so PyTorch isn't needed. They were converted from [yolo11s-pest-detection](https://huggingface.co/underdogquality/yolo11s-pest-detection) and [mobilenet_v2 plant disease identification](https://huggingface.co/linkanjarad/mobilenet_v2_1.0_224-plant-disease-identification) with `tools/export_onnx.py`.

## Setup
Needs Python 3.11.5 or newer (up to 3.14).

First, cd into the aurafarming/ folder

```bash
python3 -m venv venv
source venv/bin/activate  # on Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```bash
python app.py
```

Then open **http://127.0.0.1:5001** in your browser
