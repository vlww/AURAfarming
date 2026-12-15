![AURAfarming: Bringing computer vision to the farm](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/00-aurafarming.gif)

A field camera that watches crops for pests, plant disease and soil problems, so farmers can **spray only where the pests are, fertilize only what the soil needs, and lose less of what they grow.**

> **Code:** https://github.com/vlww/AURAfarming

> **Project Plan (full 9-page proposal PDF):** https://drive.google.com/file/d/1OC4DmfbKcseiF5CU-5XvMRemJ9M-VzKU/view?usp=sharing

> **Pitch video:** https://www.youtube.com/watch?v=bJGNi01e4lU

> **Run it yourself:** see *Run It Yourself* below. The software demo runs locally in a few commands.

---
# [Project Plan](https://drive.google.com/file/d/1OC4DmfbKcseiF5CU-5XvMRemJ9M-VzKU/view?usp=sharing)
---

## AURAfarming Summary

| | |
|---|---|
| **Project type / track** | **SPARK (Ideathon):** a research-backed proposal (market, business model, costs, 5-year plan and risk analysis in the Project Plan PDF), supported by a **working software prototype** and a physical hardware prototype |
| **Team** | Solo project: research, problem validation, hardware design, software and the business plan |
| **Problem** | Farmers lose **20–40% of crops** to pests and plant disease, and soil degradation keeps eating into yields. Without good field data, the usual response is broad, preventive spraying and heavy fertilizer and water use. That wastes chemicals, pollutes water and air, and still misses problems until they're visible. |
| **Intended users** | Farmers (small and large), the agronomists and co-ops who advise them, and government agricultural programs that distribute equipment in bulk. Community gardens and schools are a smaller group. |
| **Approach** | A solar-powered field camera (**CAMAURA v2**) with two soil probes, plus software that runs two computer vision models. A YOLO11 detector finds and counts pests, and a MobileNetV2 classifier diagnoses leaf disease. The software also tracks moisture, salinity, pH, nitrogen and temperature. Everything is turned into a risk level and one plain-language next step. |
| **Expected environmental benefit** | **Less pesticide** (treat only where scans show real pest pressure), **less excess nitrogen** (fertilize based on soil readings), **less irrigation water** (water when the soil is actually dry), and **less wasted harvest** (catch problems before they spread). |
| **How it will be measured** | A pilot with about 10 local farms comparing AURAfarming-guided plots with each farm's usual practice: pesticide applications per season, nitrogen applied per tonne harvested, irrigation water per hectare, and crop loss. |
| **Tools** | Python, Flask, Ultralytics YOLO11, SAHI, Hugging Face Transformers (MobileNetV2, PlantVillage), OpenCV, ReportLab, HTML/CSS/JavaScript. |
| **Biggest limitation** | The software demo **simulates** the soil sensor readings, and the CAMAURA v2 hardware isn't connected to the software yet. The environmental benefits above are **expected**, not yet measured in the field. |

---

![Project Overview](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/01-project-overview.gif)

AURAfarming combines three jobs that farmers normally handle separately: **scouting for pests, spotting plant disease and testing soil.** All three happen in one device that stays in the field all season.

| Part | Status | What it does |
|---|---|---|
| **CAMAURA v2** (hardware) | Physical prototype | A solar-powered camera on an extendable rod, with two soil probes at its base. It mounts beside a crop row and takes photos continuously. |
| **Pest scan** | Working software | Finds, boxes and counts pests in a photo, then gives a Low / Moderate / High risk level. |
| **Disease scan** | Working software | Diagnoses leaf disease with a confidence score, then highlights and measures the affected leaf area. |
| **Soil monitor** | Working software (simulated sensor data) | Shows moisture, salinity, pH, nitrogen and temperature, combined into a single soil health score. |
| **Field health report** | Working software | A one-click PDF that combines pest activity, disease status and soil health. |

![CAMAURA v2 prototype](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/screens/camaura-v2.png)

---

![Inspiration](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/02-inspiration.gif)

I've always been interested in computer vision, but the idea for AURAfarming was sparked by another image classification project I saw a few years ago related to classifying crops and weeds. That was the first time I'd seen the tech applied to agriculture, which encouraged me to research the problems that affect farmers worldwide. 

Three problems kept coming up everywhere I looked: pests, plant diseases, and soil degradation. The FAO puts crop losses from pests and disease alone at over $300 billion a year, and when I reached out directly to agricultural organizations in the US, Canada, Ireland, and India, every single one confirmed the same three concerns. AURAfarming was built with the goal to develop a unique solution for all three of these problems at once.

### What the organizations told me

| Organization | Country | What they said |
|---|---|---|
| **SARE** (Sustainable Agriculture Research & Education) | United States | "The short answer is 'yes' to all three." |
| **National Farmers Union** | Canada | "Pests, plant diseases, and soil degradation are issues that concern many of our members." |
| **Teagasc** | Ireland | "Soil compaction, erosion, and nutrient loss are our primary soil health challenges." |
| **FAIFA** (Federation of All India Farmer Associations) | India | "Ongoing concerns for any farmer, changing from year to year." |

Four more regional co-ops and extension offices confirmed the same concerns, so **eight organizations in four countries** confirmed all three problems in total.

### Why current approaches fall short

- **Manual field scouting** takes a lot of labor and covers only a fraction of a field at a time.
- **Preventive pesticide spraying** is applied across the whole field on a schedule, rather than where and when it's actually needed.
- **Lab soil testing** happens periodically, not continuously, so conditions can change between tests.
- **Judging by eye** is subjective and only catches problems once symptoms are visible.

### Existing solutions, and what AURAfarming does differently

| Existing approach | What it covers | Where it falls short |
|---|---|---|
| **Manual field scouting** | Pests and disease, by eye | Labor-heavy, covers a small part of the field, and only catches what's already visible |
| **Calendar-based spraying** | Pest and disease prevention | Treats the whole field whether or not pests are there |
| **Lab soil testing** | Soil nutrients and pH | A snapshot a few times a year, not a continuous reading |
| **Soil sensor platforms** (e.g. CropX) | Soil telemetry | Soil only: no pest or disease detection |
| **Photo diagnosis apps** (e.g. Plantix / PEAT) | Disease from a photo the farmer takes | Only when someone remembers to take a photo; no soil data |

**What's original about AURAfarming:**
- **Three threats, one device.** Competing tools each cover one piece. AURAfarming combines continuous pest detection, disease diagnosis and soil monitoring in a single mounted unit and a single dashboard.
- **Fully autonomous.** Once mounted, the unit watches the crop on its own. There's no drone to fly, no app to open in the field and no manual data entry.
- **Built for small farms too.** The prototype's bill of materials ($25 unit cost, $10 production cost) points toward a price individual farmers can afford, not just large operations.
- **Small-pest detection by slicing.** SAHI runs the detector on overlapping tiles at near full resolution, which is what lets it count tightly clustered pests like an aphid colony that a single full-frame pass blurs together.
- **One clear next step.** Every scan ends in a plain-language recommendation, so farmers don't need any computer vision or agronomy background.

![By the numbers: 3.7 million tonnes of pesticides used on farms in 2022; about 50% of fertilizer nitrogen is lost to the environment; about 70% of freshwater withdrawals go to agriculture; 20–40% of crops are lost to pests and plant disease](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/02b-by-the-numbers.gif)

---

![Environmental Impact](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/03-environmental-impact.gif)

## Environmental Impact

**Sustainability goal:** replace guesswork and calendar-based treatments with continuous, measured field data. Farmers can then use **less pesticide, less fertilizer and less water, and lose less of the crop they've already put resources into.**

### How AURAfarming reduces environmental harm

| Impact area | Common practice today | What AURAfarming changes | Why it matters |
|---|---|---|---|
| 🐛 **Pesticides** | Preventive spraying across the whole field on a schedule, whether or not pests are present | Every pest scan returns a **risk level based on the actual pest count**. Low risk means "keep an eye on things," not spray. Moderate risk means **targeted** treatment of nearby plants. Only high risk calls for prompt treatment, and only of that area. | Farms used **3.70 million tonnes** of pesticide active ingredients in 2022, double the 1990 level (FAO). A four-year Purdue study found that scouting with treatment thresholds cut pesticide applications by **95%** while keeping or increasing yields. |
| 🍂 **Disease treatments** | Fungicide applied preventively or after a disease is already widespread | The disease scan measures **how much of the leaf is affected**. Minor cases get non-chemical steps (improve airflow, remove early affected leaves). A labeled treatment is suggested only at Moderate, and isolate-and-treat only at Severe. | Catching disease early means a smaller, more local response instead of treating the whole crop late. |
| 🌱 **Nitrogen fertilizer** | Fertilizer applied on a fixed plan, often on the high side to avoid the risk of too little | Live **nitrogen** readings show when the soil actually needs more, so farmers can fertilize to the reading instead of to habit. | Globally, about **half of the nitrogen** added to cropland ends up in the environment instead of the crop. Excess nitrogen pollutes water and can become **nitrous oxide**, a greenhouse gas about 300× more potent than CO₂. |
| 💧 **Water & salinity** | Irrigation on a fixed schedule; salt buildup noticed only when yields drop | **Moisture** readings show when the soil is actually dry. **Salinity** readings flag salt buildup, a common result of over-irrigation, before it damages the soil. | Agriculture accounts for about **70% of the world's freshwater withdrawals** (FAO). |
| 🌾 **Wasted harvest** | Problems found when someone next walks that row, often after they've spread | The camera watches continuously, so pests and symptoms can be flagged as soon as they're visible in a photo. | Every crop lost to pests or disease also wastes the land, water, fertilizer and fuel that went into growing it. FAO estimates **20–40%** of crops are lost this way. |
| 🪨 **Soil degradation** | Lab tests a few times a year | A **composite soil health score** tracked over time shows when pH, salinity or nitrogen is drifting the wrong way. | The project plan cites up to **30–50% yield loss** in the most eroded areas. Healthy soil holds water and nutrients better, so it needs fewer inputs. |
| ☀️ **The device itself** | Drones, repeated scouting trips, grid-powered equipment | CAMAURA v2 runs on **solar power**, with no battery swaps or power lines. The software is lightweight and runs on an ordinary laptop, with no cloud GPU needed for each scan. | Monitoring shouldn't create more emissions than it saves. |

### The decision rules in the current software

These rules come straight from the code. They're how a scan turns into an action, and how they reduce unnecessary treatments:

| Scan | Result | Recommendation the farmer sees |
|---|---|---|
| **Pest scan** | **Low** (0–1 pests) | "Low pest activity. Keep an eye on things during your regular walk-through." → **no spraying** |
| | **Moderate** (2–4 pests) | "Some pest activity found. Check nearby plants and consider **targeted** treatment." |
| | **High** (5+ pests) | "High pest activity detected. Inspect the area closely and treat promptly to protect your crop." |
| **Disease scan** | **Healthy** | "No action needed. Continue routine monitoring." |
| | **Minor** (under 12% of leaf affected) | "Monitor closely and improve airflow around plants; remove any early affected leaves." → **no chemicals** |
| | **Moderate** (12–28%) | "Remove affected leaves and consider a labeled treatment for the diagnosed condition. Avoid overhead watering." |
| | **Severe** (28% or more) | "Isolate affected plants promptly and treat. Disease appears to be spreading." |
| **Soil monitor** | **Score 0–100** | Weighted from moisture (30%, best near 55%), salinity (25%, penalized above 1.2 dS/m), pH (25%, best near 6.5) and nitrogen (20%). |

### How the impact will be measured

The environmental benefit is **expected, not yet proven**, so the plan is to measure it directly. During the planned **Year 1 pilot with about 10 local farms**, each farm would run AURAfarming-guided plots side by side with plots under its usual practice:

| Metric | How it's measured | What success looks like |
|---|---|---|
| **Pesticide applications per season** | Farm spray records, guided vs. usual plots | Fewer applications on guided plots |
| **Pesticide active ingredient (kg/ha)** | Product labels × amount applied | Lower kg/ha |
| **Nitrogen use efficiency** | Nitrogen applied ÷ crop harvested | More crop per kg of nitrogen |
| **Irrigation water (m³/ha)** | Irrigation logs or flow meters | Less water for the same yield |
| **Crop loss to pests and disease (%)** | Harvest records and field counts | Equal or lower loss |
| **Soil health score trend** | CAMAURA v2 soil probes over the season | Stable or improving |

**Illustrative example (an assumption, not a result):** in a multi-farm study of watermelon fields, growers averaged about **5 insecticide applications per field per season**, and how often they sprayed was poorly related to actual pest counts. If AURAfarming's risk levels let a farm like that skip just **2 of those 5 sprays** in areas where scans show low pest activity, that's **40% fewer applications** for that field. Whether AURAfarming reaches numbers like this is exactly what the pilot is meant to test.

---

![Who It's For](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/04-who-its-for.gif)

## Who It's For

| User | What they need | How AURAfarming helps |
|---|---|---|
| **Individual farmers** (small and large) | To know where and when to act without walking every row | A dashboard with a pest risk level, a disease diagnosis and a soil score, each with one clear next step. No computer vision or agronomy background needed. |
| **Agronomists & co-ops** | Reliable field information from the farms they advise | A one-click **PDF field health report** a farmer can send instead of typing up notes |
| **Government agricultural programs** | Affordable equipment they can distribute in bulk | A low-cost unit (the plan's bill of materials: **$25 unit cost, $10 production cost**). Government agencies make up an estimated **83%** of the addressable market. |
| **Community gardens & schools** | Simple monitoring on a small budget | The same device and dashboard at a smaller scale, which also makes it a hands-on teaching tool |

---

![What It Does](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/05-what-it-does.gif)

AURAfarming is a crop monitoring system with a hardware concept, *CAMAURA v2*, and a working software demonstration. The physical cameras continuously take photos of crops, and two computer vision models process the images. One scans for pests and draws a bounding box around each one it finds, the other classifies leaf photos for signs of disease. Both feed into a plain language risk assessment with a severity rating and treatment recommendation, so the farmer gets an answer and is able to take action accordingly. That data sits alongside a live soil health dashboard that tracks moisture, salinity, pH, nitrogen, and temperature, rolled into a single composite score on one simple interface, so a full picture of the field is easily visible instead of having to rely on three separate systems.

### A walk through the app

1. **Dashboard:** a snapshot of the whole field, with the latest pest risk, disease status and soil health score.
2. **Pest scan:** upload a crop photo and tap scan. Each pest gets a bounding box, and the app shows counts by species, a risk level and a recommendation.
3. **Disease scan:** upload a leaf photo. The app returns a diagnosis, a confidence score, the share of the leaf affected (highlighted in red) and the next most likely alternatives.
4. **Soil monitor:** live moisture, salinity, pH, nitrogen and temperature readings, a 0–100 soil health score and a trend chart over time.
5. **Field health report:** export everything as a plain-language PDF, labeled "for field reference only, not a substitute for professional agronomic advice."

### Example results

| Pest scan | Disease scan |
|---|---|
| ![Pest scan result with bounding boxes](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/screens/pest-scan.jpg) | ![Disease scan result with affected areas in red](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/screens/disease-scan.jpg) |
| **17 pests** detected (8 Limacodidae, 9 aphids), 98.8% leaf coverage, **High risk**: "Inspect the area closely and treat promptly." | **Early Blight**, 83.6% confidence, **74.1%** of the leaf affected, **Severe**. Alternatives: Black Rot 11.5%, Leaf Scorch 1.3%. |

![Disease diagnosis screen](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/screens/disease-diagnosis.png)

![Soil monitor with a soil health score of 88](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/screens/soil-monitor.png)

![Generated field health report](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/screens/pdf-report.png)

### The hardware: CAMAURA v2

![CAMAURA v2 labeled diagram](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/screens/camaura-v2-diagram.png)

| Feature | Why it's there |
|---|---|
| **Solar panels + sun shield** | Runs without battery swaps or a power line, and protects the electronics from heat |
| **AI-integrated camera with fisheye lens** | Captures a wide view of the crop for pest and disease scans |
| **Extendable rod** | Raises the camera as the crop grows, keeping the plant in frame from seedling to full height (added after reviewer feedback) |
| **Two soil monitor probes** | Measure moisture, salinity, pH, nitrogen and temperature at the base of the plant |
| **Data antennae + LED status indicator** | Send readings to the dashboard and show at a glance that the unit is working |
| **Battery compartment, main control PCB, compact base** | Store solar power and run the unit |

---

![How It Was Built](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/06-how-it-was-built.gif)

The software runs as a local Flask (Python) app, with the frontend built using Jinja2 templates and plain HTML, CSS, and JavaScript rather than a frontend framework, so the whole thing stays lightweight and easy to run, even in a rural area without reliable internet.

- **Pest detection** uses a Ultralytics YOLO11 computer vision model, pulled from the Hugging Face Hub, fine-tuned for pest identification. Photos are run through SAHI (Slicing Aided Hyper Inference), which tiles each image into overlapping slices, runs detection on each tile at near full resolution, and merges the results. This is what makes it possible to catch small or tightly clustered pests, like an aphid colony, that a single full frame pass tends to blur together or miss. OpenCV draws the bounding boxes and labels back onto the original photo.

- **Disease detection** uses a MobileNetV2 image classifier from Hugging Face Transformers, fine-tuned on the PlantVillage dataset. Rather than relying on the `transformers` pipeline's built in label resolution, inference is run manually and class names are read straight from the model's own `id2label` config. A complementary OpenCV heuristic with HSV color thresholding, refined with GrabCut foreground segmentation, highlights the likely affected regions on the leaf as a visual aid alongside the model's diagnosis.

- **Soil monitoring** uses a canvas line chart with no external charting library for the dashboard's trend view to keep the app dependency light for spotty rural connections. The current software demo simulates realistic sensor drift for moisture, salinity, pH, nitrogen, and temperature, standing in for the physical soil probes on *CAMAURA v2* while hardware integration is in progress.

The full source is on [GitHub](https://github.com/vlww/AURAfarming), with more detail on the model pipeline and setup instructions if you want to run it yourself.

### Pipeline

```
Crop photo ──▶ SAHI slicing (512 px tiles, 20% overlap) ──▶ YOLO11 pest detector ──▶ merge + remove duplicate boxes
                                                                                      └─▶ counts by species ──▶ Low / Moderate / High risk ──▶ recommendation

Leaf photo ──▶ MobileNetV2 (PlantVillage) ──▶ top-3 diagnoses + confidence
           └─▶ GrabCut + HSV color mask ──▶ % of leaf affected ──▶ Minor / Moderate / Severe ──▶ recommendation

Soil probes (simulated in demo) ──▶ moisture, salinity, pH, nitrogen, temperature ──▶ 0–100 soil health score ──▶ trend chart

All three ──▶ dashboard + one-click PDF field health report (ReportLab)
```

### Technical details

| Component | Details |
|---|---|
| **Pest model** | YOLO11s fine-tuned for pest detection (`underdogquality/yolo11s-pest-detection` on the Hugging Face Hub) |
| **Small-object detection** | SAHI sliced inference: 512 px tiles with 20% overlap. Detection confidence threshold 0.15, which can be changed with the `PEST_CONF_THRESHOLD` environment variable. Overlapping duplicate boxes are merged, keeping the most confident one. |
| **Disease model** | MobileNetV2 fine-tuned on PlantVillage (`linkanjarad/mobilenet_v2_1.0_224-plant-disease-identification`). Labels are read directly from the model's `id2label` config. |
| **Affected-area overlay** | OpenCV GrabCut separates the leaf from the background, an HSV mask finds non-green and dark tissue, and morphological clean-up removes noise |
| **Soil score** | Weighted mix of moisture, salinity, pH and nitrogen (see Environmental Impact) |
| **Report** | ReportLab PDF combining pest, disease and soil results |
| **Frontend** | Jinja2 templates, plain HTML/CSS/JS, and a hand-drawn canvas chart (no frontend framework or chart library) |
| **Runs on** | A local Flask server. After the first run downloads the model weights, scans run on the local machine. |

---

![Testing & Results](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/07-testing-and-results.gif)

## Testing & Results

| Test | What I checked | Result |
|---|---|---|
| **Hard case: dense pest cluster** | A photo with **18 pests** on one plant, many overlapping or partly hidden | After tuning, the detector counted **17 of 18**. |
| **Too strict vs. double counting** | Ran real test photos while adjusting the confidence threshold and how overlapping tiles are merged | A high threshold missed real pests, and a low one counted the same pest twice across tiles. A threshold of 0.15 plus duplicate-box removal balanced the two. |
| **Disease labels** | Ran leaf photos with known diseases | At first every result came back "Unknown" because of a label lookup bug. After the fix, real class names come through, with confidence scores and alternatives (for example, Early Blight at 83.6%). |
| **Affected-area overlay** | Leaves with very dark lesions, and photos with lots of background | The overlay missed dark spots and flagged background as diseased. Adding GrabCut foreground segmentation and a separate darkness mask fixed both without bringing the other problem back. |
| **Healthy leaves** | Photos the model labels as healthy | The app reports 0% affected and "No action needed," so it doesn't suggest treating healthy plants. |

---

![Challenges](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/08-challenges.gif)

Both models needed a lot of iterative tuning to get right. The pest detector would either be too conservative and miss real pests, or overcount by detecting the same pest more than once across overlapping tiles. Getting the confidence threshold right took a lot of trial and error against real test photos.

The disease model had two separate issues. First, diagnoses were coming back as Unknown no matter what was in the photo. It turned out the `transformers` pipeline's internal label lookup was silently falling back to placeholder labels instead of real class names, so nothing ever matched. Reading the label mapping directly off the model's own config fixed this issue. Additionally, the color based overlay that highlights affected leaf area was missing genuinely dark spots and sometimes flagging plain background as diseased. Both traced back to how the foreground and background segmentation was interacting with the darkness threshold, and both took several rounds of tuning to balance against each other without reintroducing the other problem.

---

![Accomplishments](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/09-accomplishments.gif)

I'm especially proud of how accurate the pest scanner ended up. One of my main test images had 18 different pests on a single plant, many overlapping or partly hidden, which is a difficult case in the context of object detection. After tuning, the model landed on a count of 17, which validated that the threshold fine-tuning had paid off.

I also really love the PDF export feature. It generates a full field health report, pulling together pest activity, plant disease status, and soil health into one plain language summary. This tool could be especially useful if a farmer needs to send a quick report of their field to an agronomist or co-op, saving them from having to type up notes by hand.

---

![What I Learned](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/10-what-i-learned.gif)

Before I built anything, I learned how important it is to validate a problem before trying to solve it. I reached out to agricultural organizations like SARE, the National Farmers Union, Teagasc, and FAIFA, and hearing directly from people in the industry that pests, disease, and soil degradation were real ongoing concerns for their farmers gave me confidence I was building toward something that actually mattered, not just a problem I assumed existed.

I also learned a lot about hardware design, which definitely isn't my strong suit. Building even a rough prototype of the *CAMAURA* camera housing was difficult, but creating a quick prototype as well as a feedback form for suggestions helped me make substantial improvements. The responses I received on the feedback form included questions about mounting and power, which gave me the idea to incorporate an extendable rod and solar panels in v2. This taught me that feedback from others is important to not only integrate suggestions, but to help generate your own ideas.

I also learned that **the environmental value of a monitoring tool comes from the decisions it changes.** A pest count is only useful if it changes whether someone sprays. That's why every scan in AURAfarming ends in a specific recommendation instead of just a number.

---

![Limitations](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/11-limitations.gif)

## Limitations

1. **Soil data is simulated.** The software demo generates realistic, drifting soil readings in place of the CAMAURA v2 probes, which aren't wired into the software yet.
2. **The hardware isn't connected or field-tested yet.** CAMAURA v2 is a physical prototype, and the scans in the demo use uploaded photos rather than photos from the mounted camera.
3. **The environmental benefits are expected, not measured.** Reductions in pesticide, fertilizer and water use still need to be shown in the planned farm pilot.
4. **The models are pre-trained and fine-tuned by others.** The disease model was trained on PlantVillage, which is mostly close-up leaf photos on plain backgrounds, so accuracy on messy real-field photos may be lower. It also only recognizes the crops and diseases in that dataset.
5. **Pest risk is based on count, not species-specific thresholds.** Low / Moderate / High uses the total number of pests in a photo. Real economic thresholds differ by pest and crop and would need agronomist input.
6. **One camera sees one spot.** Each unit monitors the area it's mounted at, so covering a whole field would take several units or a rotating schedule.
7. **The soil score is a simple weighted formula.** Ideal moisture, pH and nitrogen levels differ by crop and soil type, and the current score doesn't adjust for that.
8. **Recommendations are general guidance.** Reports are labeled "for field reference only, not a substitute for professional agronomic advice."

---

![What's Next](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/12-whats-next.gif)

The near term goal is building a working *CAMAURA* hardware prototype and wiring it into the existing software, so soil readings come from real sensors instead of a simulation.

Beyond that, the plan follows a 5 year path. The first few years involve R&D, prototype refinement, and initial government partnerships. Eventually, if the prototype was manufactured, the plan would be to target a stabilized deployment across roughly large-scale farms on multiple continents. Given that government agencies make up an estimated 83% of the addressable market, prioritizing that channel early is the fastest path to the break even point the model is built around. The full 5 year timeline can be found in the [Project Plan](https://drive.google.com/file/d/1OC4DmfbKcseiF5CU-5XvMRemJ9M-VzKU/view?usp=sharing), along with a budget breakdown and risk analysis.

| Year | Focus | Environmental milestone |
|---|---|---|
| **Year 1** | R&D & design; testing with ~10 local farms | Measure pesticide, nitrogen and water use on guided vs. usual plots |
| **Year 2** | Marketing & sales; partnering with government programs | Publish pilot results; set crop-specific pest and soil thresholds with agronomists |
| **Year 3** | Manufacturing; ~10,000 units a year, ~50 farms | Retrain models on real field photos collected by CAMAURA units |
| **Year 4** | Scaling up through agribusiness partnerships; ~30,000 units a year | Add input-savings tracking to the field health report |
| **Year 5** | Stabilized deployment across ~200 farms on multiple continents | Report total pesticide, fertilizer and water saved across the network |

**Next software steps:** connect the real soil probes, add crop-specific soil targets, add a "spray map" showing exactly which plants need treatment, and track how many treatments were avoided over time.

---

## Feasibility: Can This Actually Be Built and Deployed?

**What already exists today:**
- A **working software prototype** (pest scan, disease scan, soil dashboard and PDF report) that runs locally from the public repo.
- A **physical CAMAURA prototype**, already redesigned once (v2) based on reviewer feedback.
- Two **pre-trained, open-source models** (YOLO11 and MobileNetV2), so no expensive model training is needed to start.
- Problem validation from **eight agricultural organizations in four countries**.

**Business model** (from the Project Plan):

| Revenue line | Status | Price |
|---|---|---|
| Hardware sale (camera + sensor unit) | Current | $25 unit cost, $10 production cost |
| Basic subscription (real-time soil and crop health reports) | Current | $20 per year |
| Installation & maintenance | Current | $100 per farm, per year |
| Data services for agribusiness and researchers | Future | Not yet priced |

- **Year 1 revenue per farm:** $145. **Recurring revenue per farm:** $120 per year.
- **Projected break-even:** about **150 active farms**, with a projected **35% margin by Year 2**. These are early-stage projections, not measured results.
- **Go-to-market:** government agricultural programs first, since they make up an estimated **83%** of the addressable market and buy in bulk. Individual farmers and community gardens follow.

**Key risks and how they're handled:**

| Risk | Mitigation |
|---|---|
| Model accuracy in real fields | Continued field testing on real farm photos; confidence scores shown on every result |
| Weather damage to field units | Sun shield already in the design; ruggedized enclosure and a replacement plan |
| Spotty rural connectivity | Lightweight local software, plus planned on-device buffering so scans sync later |
| High upfront cost | Government bulk orders to reach break-even faster |
| Farmer skepticism | Pilot programs, demonstrations, transparent confidence scores and outreach through agricultural organizations |
| A missed detection | Reports labeled "for field reference only," and high-risk alerts prompt the farmer to confirm in person |
| Scaling manufacturing | Phased targets (10,000 units by Year 3, 30,000 by Year 4) instead of an immediate jump |

The full **5-year timeline, cost structure, SWOT and PESTLE analysis** are in the Project Plan PDF.

## Potential Impact

- **For a farm:** in the Project Plan's illustrative example, a $60,000 farm losing 25% of its crop has **$15,000** at risk each year. Recovering just 30% of that through earlier detection protects **$4,500**, about **31×** the $145 Year 1 cost. *(An illustrative calculation, not a measured result.)*
- **For the environment:** fewer unnecessary pesticide sprays, less excess fertilizer and less irrigation water (see Environmental Impact above).
- **At scale:** the plan targets deployment across about **200 farms on multiple continents** by Year 5, through government programs that can distribute units in bulk. Data from deployed units can then be used to retrain the models on real field conditions, so accuracy improves as adoption grows.

---

![Run It Yourself](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/13-run-it-yourself.gif)

## Run It Yourself

**Requirements:** Python 3 and an internet connection for the first run (to download the model weights).

```bash
git clone https://github.com/vlww/AURAfarming.git
cd AURAfarming

python3 -m venv venv
source venv/bin/activate        # on Windows: venv\Scripts\activate
pip install -r requirements.txt

python app.py
```

Then open **http://127.0.0.1:5001** in your browser.

- **Pest scan:** upload a photo of a plant with insects on it.
- **Disease scan:** upload a clear photo of a single leaf (PNG or JPG, up to 12 MB).
- **Soil monitor:** readings update automatically (simulated in the current demo).
- **Report:** export the field health PDF from the dashboard.

---

## Built With

| Area | Tools |
|---|---|
| **Computer vision** | Ultralytics YOLO11, SAHI, Hugging Face Transformers (MobileNetV2), PyTorch, OpenCV |
| **Pre-trained models** | `underdogquality/yolo11s-pest-detection`, `linkanjarad/mobilenet_v2_1.0_224-plant-disease-identification` |
| **Dataset** | PlantVillage (used to train the disease model) |
| **App** | Python, Flask, Jinja2, HTML/CSS/JavaScript, HTML canvas |
| **Reports** | ReportLab |
| **Hardware prototype** | CAMAURA v2: solar panels, camera with fisheye lens, extendable rod, soil probes |

### References

- FAO, Pesticides use and trade 1990–2022: https://www.fao.org/statistics/highlights-archive/highlights-detail/pesticides-use-and-trade-1990-2022/en
- Purdue University, as-needed pesticide use study (2021): https://www.purdue.edu/newsroom/releases/2021/Q4/as-needed-pesticide-use-brings-wild-bees,-increases-watermelon-yield-without-reducing-corn-profits.html
- Watermelon insecticide use and IPM economics: https://pmc.ncbi.nlm.nih.gov/articles/PMC7136195
- Lassaletta et al., 50-year trends in nitrogen use efficiency, *Environmental Research Letters* (2014): https://ui.adsabs.harvard.edu/abs/2014ERL.....9j5011L
- Eos, "Half of nitrogen applied to crops is lost": https://eos.org/articles/index-suggests-that-half-of-nitrogen-applied-to-crops-is-lost
- FAO, The State of Food and Agriculture 2020 (water): https://www.fao.org/state-of-food-agriculture/2020/en/
- FAO crop loss figures, Agriculture and Agri-Food Canada and European Union soil degradation figures: see the Project Plan
