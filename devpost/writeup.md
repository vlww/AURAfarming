![AURAfarming: Bringing computer vision to the farm. Live at aurafarming-demo.vercel.app](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/v2/00-aurafarming.gif)

AURAfarming checks crops for pests, plant disease and soil problems, then explains **why the problem may be there, what to do next and which other crops could be hit.** The goal is for farmers to **spray only where the pests are, fertilize only what the soil needs, and lose less of what they grow.**

> **Try it now, nothing to install:** https://aurafarming-demo.vercel.app
>
> **Code:** https://github.com/vlww/AURAfarming
>
> **Pitch video:** https://www.youtube.com/watch?v=bJGNi01e4lU
>
> **Project Plan (9-page PDF):** https://drive.google.com/file/d/1OC4DmfbKcseiF5CU-5XvMRemJ9M-VzKU/view?usp=sharing

**One-minute tour:** open the [disease scan](https://aurafarming-demo.vercel.app/disease), upload a photo of one leaf, then select **See what this connects to**. No photo handy? The [plant graph](https://aurafarming-demo.vercel.app/graph) and [soil monitor](https://aurafarming-demo.vercel.app/soil) work right away.

![Four ideas behind it. Explain: every diagnosis comes with causes, next steps and the crops at risk. Run: two vision models and a knowledge graph, live on the web. Protect: treat only what a scan shows. Guide: one clear next step in plain words.](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/v2/00b-four-ideas.gif)

---

![Project Overview](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/v2/01-overview.gif)

Farmers lose **20–40% of crops** to pests and plant disease every year. Without good field data, the usual answer is to spray, water and fertilize everything, just in case. That costs money, pollutes water and air, and still misses problems until they're easy to see.

AURAfarming brings three separate jobs into one place: **scouting for pests, spotting disease and testing soil.**

| Part | Status | What it does |
|---|---|---|
| **Pest scan** | Live | Finds, boxes and counts pests in a photo, then gives a Low, Moderate or High risk level |
| **Disease scan** | Live | Names the disease, shows how sure it is, and measures how much of the leaf is affected |
| **Plant graph** | Live, new | Links each scan to its likely causes, next steps and other crops at risk, with a source for every fact |
| **Field report** | Live | Puts everything in a one-click PDF |
| **Soil monitor** | Live, with simulated readings | Shows moisture, salinity, pH, nitrogen and temperature as one soil score |
| **CAMAURA v2** | Physical prototype, not connected yet | A solar-powered field camera with two soil probes |

### New in this version

The first version, from August 2026, ran only on my own computer and stopped at a diagnosis. This version adds:

- **The plant graph**, which turns a diagnosis into an explanation
- **A public website**, so anyone can try it on a phone or laptop
- **Smaller, faster models** that run without PyTorch or a graphics card
- **Scan history that stays private to each visitor**, with no photos stored
- **A fix for healthy leaves**, which could be reported as diseased

---

![Inspiration](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/v2/02-inspiration.gif)

I've always been interested in computer vision, but the idea for AURAfarming was sparked by another image classification project I saw a few years ago related to classifying crops and weeds. That was the first time I'd seen the tech applied to agriculture, which encouraged me to research the problems that affect farmers worldwide.

Three problems kept coming up everywhere I looked: pests, plant diseases, and soil degradation. The FAO puts the yearly cost of plant diseases at more than $220 billion and invasive insects at $70 billion or more. When I reached out directly to agricultural organizations in the US, Canada, Ireland, and India, they confirmed the same concerns.

| Organization | Country | What they said |
|---|---|---|
| **SARE** (Sustainable Agriculture Research & Education) | United States | "The short answer is 'yes' to all three." |
| **National Farmers Union** | Canada | "Pests, plant diseases, and soil degradation are issues that concern many of our members." |
| **Teagasc** | Ireland | "Soil compaction, erosion, and nutrient loss are our primary soil health challenges." |
| **FAIFA** (Federation of All India Farmer Associations) | India | "Ongoing concerns for any farmer, changing from year to year." |

Four more regional co-ops and extension offices said the same, for a total of **eight organizations in four countries**.

---

![Why It's Different](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/v2/03-what-makes-it-different.gif)

Naming the disease on a sick leaf is only the start. A farmer's next questions are harder: *Why is it here? What do I do? Is the next row in danger?* AURAfarming is built around those questions.

| Existing approach | What it covers | What's missing |
|---|---|---|
| **Walking the field** | Pests and disease, by eye | Slow, and covers a small part of the field |
| **Spraying on a schedule** | Prevention | Treats the whole field whether or not pests are there |
| **Lab soil tests** | Nutrients and pH | A snapshot a few times a year |
| **Soil sensors** | Soil data, all season | Readings alone don't show what's on the leaves |
| **Photo diagnosis apps** (such as Plantix) | Pests and disease from a photo, with treatment advice | Someone has to remember to take the photo, and there's no soil probe beside the plant |

**What's new here:**

- **It connects the dots.** Pests, diseases, crops, weather and treatments sit in one graph, so one scan can warn you about a different crop, and you can explore the whole map yourself.
- **It shows its work.** Every plant fact links to the page it came from. Estimates are labeled as estimates.
- **It tells you what it can't know.** Early blight spreads in wet weather, and a soil probe can't measure wet leaves. The app says so, and tells you what to look for instead.
- **It treats "do nothing" as a good answer.** A healthy leaf or a low pest count gets "keep an eye on it," not a push to spray.
- **It's designed for small farms too.** The planned price is $25 per unit.

---

![What It Does](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/v2/04-what-it-does.gif)

### 1. Scan a photo

| Pest scan | Disease scan |
|---|---|
| ![Pest scan of a crowded stem with 19 pests boxed and a High risk level](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/v2/screens/pest-scan.jpg) | ![Disease scan showing early blight with affected areas in red](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/v2/screens/disease-scan.jpg) |
| Every pest gets a box. You see the count, the species and the risk level. | You see the diagnosis, the confidence, the affected area in red, and the next most likely answers. |

### 2. See why, and what to do

![Potato early blight explained: why it may be here, what to do next, and other crops at risk, each with a source](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/v2/screens/graph-why.jpg)

### 3. Check the whole field

![Dashboard with pest risk, plant disease, soil health and next steps](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/v2/screens/dashboard.jpg)

![Soil monitor with a soil score, five current readings and a trend chart](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/v2/screens/soil-monitor.jpg)

### 4. Share it

One click makes a PDF field report to send to an agronomist or co-op.

![PDF field health report covering pests, disease and soil](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/v2/screens/pdf-report.jpg)

### The hardware: CAMAURA v2

The app takes uploaded photos today. **CAMAURA v2** is the field unit designed to take them automatically.

![CAMAURA v2 labeled diagram](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/screens/camaura-v2-diagram.png)

| Feature | Why it's there |
|---|---|
| **Solar panels and sun shield** | No battery swaps or power line, and less heat on the electronics |
| **Camera with fisheye lens** | A wide view of the crop |
| **Extendable rod** | Keeps the plant in frame as it grows (added after reviewer feedback) |
| **Two soil probes** | Readings at the base of the plant |
| **Antennae and status light** | Sends data, and shows at a glance that the unit is working |

---

![The Plant Graph](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/v2/05-plant-graph.gif)

The plant graph is the biggest addition. It's a map of **14 crops, 22 diseases, 8 pests, 10 growing conditions and 19 next steps**, joined by **110 links**. Each link is one plain fact, such as "Early blight infects tomato," with its source beside it.

When you scan a plant, the scan joins that map. The app then follows the links to answer three questions:

| Question | How the graph answers it |
|---|---|
| **Why may it be here?** | Finds the conditions that favor the problem and compares them with the soil reading. A match is marked. Anything the probe can't measure becomes something to check yourself. |
| **What should I do?** | Lists the steps linked to that problem, such as mulching, rotating crops or watering at the base |
| **What else is at risk?** | Finds other crops the same problem attacks, and puts the ones you've already scanned first |

![The graph around one scan, linking early blight to conditions, next steps and crops](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/v2/screens/graph-scan.jpg)

You can also open the whole map, or pick any two items and **trace the shortest chain of facts between them**:

![The whole plant graph, with crops, diseases, pests, conditions and next steps](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/v2/screens/graph-everything.jpg)

![Tracing a connection from wet leaves to tomato through Septoria leaf spot](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/v2/screens/graph-trace.jpg)

**Built with [Graphify](https://github.com/Graphify-Labs/graphify).** Graphify is best known for mapping codebases. Here it maps a farm. It does real work in the app:

- It builds the graph from the sourced facts, your scans and the latest soil reading.
- It tags each link as **extracted** (a sourced fact or a real scan) or **inferred** (a guess from the soil reading). The page draws inferred links as dashed lines.
- Its impact search, made to answer "what breaks if I change this code?", answers "what threatens this crop?" instead.
- Run the app locally and the same graph works with Graphify's own command line tool.

![Under the hood: 102 pest classes plus 38 leaf classes, 110 sourced links, 41 references, and about 2 seconds for a leaf diagnosis on the live site](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/v2/05b-under-the-hood.gif)

---

![How It Was Built](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/v2/06-how-it-was-built.gif)

![Diagram: pest photos, leaf photos and soil readings feed the plant graph, which feeds the dashboard, interactive graph and PDF report](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/v2/06b-architecture.png)

| Part | How it works |
|---|---|
| **Pest detection** | A YOLO11 model looks at overlapping 512-pixel tiles as well as the whole photo, so small, crowded insects don't blur together. This slicing method is called SAHI. Duplicate boxes are then removed. |
| **Disease detection** | A MobileNetV2 model trained on PlantVillage gives its top three answers. |
| **Affected area** | OpenCV separates the leaf from the background (GrabCut), then a color and darkness mask finds damaged tissue. |
| **Plant graph** | Graphify and NetworkX in Python, drawn in the browser with vis-network |
| **Running the models** | Both models were converted from PyTorch to ONNX and run on an ordinary processor. |
| **Website** | Flask on Vercel, with plain HTML, CSS and JavaScript |
| **Report** | ReportLab |

**Getting it online was its own engineering problem.** The host limits an app to 500 MB, and the original PyTorch setup was over 800 MB. Converting the models meant rewriting the photo slicing, box merging and image preparation without the original libraries, then checking the answers against the old version.

**Privacy came from the design.** The website never stores photos. Each visitor's recent results stay in their own browser, so nobody sees anyone else's.

---

![Testing & Results](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/v2/07-testing-and-results.gif)

| Test | What I checked | Result |
|---|---|---|
| **Crowded pests** | A photo where I counted **18 pests**, many overlapping | Tuning brought the count to **17**. The live site counts **19**, because a few insects are boxed twice. |
| **Converted disease model** | Old and new versions on 5 different leaf photos | **Same diagnosis on all 5**, with matching confidence |
| **Converted pest model** | Old and new versions on 10 different crop photos | **Same boxes on 9 of 10.** The tenth had one extra borderline box. |
| **Speed** | One of my larger leaf photos | Outlining the leaf went from **over a minute to under a second** |
| **Live site** | Real scans on the public link | About **2 seconds** for disease and **5 to 12 seconds** for pests |
| **Privacy** | Two visitors at once | The second visitor couldn't see the first one's scans |
| **Healthy leaves** | All 12 healthy labels in the disease model | All 12 now lead to "No action needed" |
| **Automated tests** | 13 tests covering scans, bad uploads, the graph and privacy | **All pass** |

These are checks on a small set of photos, not a field accuracy score. That comes with the farm pilot.

---

![Helping the Planet](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/v2/08-environmental-impact.gif)

![Why it matters: 3.7 million tonnes of pesticides used on farms in 2022; about 50% of fertilizer nitrogen lost to the air and water; about 70% of freshwater withdrawals go to agriculture; 20–40% of crops lost to pests and plant disease](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/v2/08b-by-the-numbers.gif)

A healthy plant that isn't sprayed is a win. AURAfarming aims to replace "treat everything, just in case" with "treat this, here, for this reason."

| Impact | What happens today | What AURAfarming changes |
|---|---|---|
| 🐛 **Less pesticide** | Whole fields sprayed on a schedule | Advice follows the pest count: keep watching, treat nearby plants, or act now. In a multi-year Purdue study of corn and watermelon, spraying only when scouting showed a need cut insecticide use by **95%** while keeping or improving yields. |
| 🍂 **Fewer fungicides** | Treating early, or too late | Small infections get airflow, pruning and watering advice before any chemicals |
| 🌱 **Less excess nitrogen** | Extra fertilizer, to be safe | Readings show when soil needs more. About **half** of the nitrogen added to cropland is lost to the environment, and some becomes nitrous oxide, a greenhouse gas roughly **270 times** stronger than CO₂. |
| 💧 **Less water** | Watering on a schedule | Moisture readings show when soil is dry, and salinity readings flag salt buildup |
| 🌾 **Less wasted food** | Problems found after they spread | Catching them early protects the land, water and fuel already spent on the crop |
| ☀️ **A light footprint** | Fuel for repeat scouting trips | A solar-powered unit, and models small enough to run without a graphics card |

### The rules behind the advice

| Scan | Result | What the farmer sees |
|---|---|---|
| **Pests** | **Low** (0–1) | "Keep an eye on things during your regular walk-through." **No spraying.** |
| | **Moderate** (2–4) | "Check nearby plants and consider targeted treatment." |
| | **High** (5 or more) | "Inspect the area closely and treat promptly to protect your crop." |
| **Disease** | **Healthy** | "No action needed. Continue routine monitoring." |
| | **Minor** (under 12% of the leaf) | "Monitor closely and improve airflow around plants; remove any early affected leaves." **No chemicals.** |
| | **Moderate** (12–28%) | "Remove affected leaves and consider a labeled treatment for the diagnosed condition." |
| | **Severe** (28% or more) | "Isolate affected plants promptly and treat." |

### How I'll prove it

These benefits are **expected, not yet measured**. The Year 1 pilot would compare AURAfarming plots with each farm's usual practice on about 10 local farms:

| What's measured | What success looks like |
|---|---|
| Pesticide applications and kg per hectare | Fewer and lower |
| Nitrogen applied per tonne harvested | Less |
| Irrigation water per hectare | Less, for the same yield |
| Crop lost to pests and disease | Equal or lower |
| Soil score over the season | Steady or improving |

---

![Built to Last](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/v2/09-built-to-last.gif)

### Who it's for

| User | What they get |
|---|---|
| **Farmers**, small and large | One clear next step, without walking every row |
| **Agronomists and co-ops** | A field report they can read in a minute |
| **Government farm programs** | A low-cost unit they can hand out in bulk. The plan estimates they make up **83%** of the reachable market. |
| **Community gardens and schools** | A free website that teaches how plants, pests and weather connect |

### How it pays for itself

| Income | Price |
|---|---|
| Camera and sensor unit | $25 (about $10 to make) |
| Basic subscription | $20 per year |
| Installation and maintenance | $100 per farm, per year |

- **Break-even:** about **150 active farms**, by the plan's estimate.
- **For one farm:** a $60,000 farm losing 25% of its crop has $15,000 at risk. Saving 30% of that protects **$4,500 a year**, against a first-year cost of $145. This is an example, not a measured result.

### Why it can keep growing

- **Knowledge is easy to add.** Plant facts live in one readable file. A new crop or disease needs a few lines and a source, not a retrained model.
- **It's cheap to run.** The software needs no graphics card, and the website runs on a free hosting plan.
- **It's open.** The code is public and builds on open-source models and tools.
- **It can get better with use.** With farmers' permission, field photos could help retrain the models for real conditions.

| Risk | Plan |
|---|---|
| Models struggle on messy field photos | Test on real farms, and show confidence on every diagnosis |
| Farmers don't trust it | Sources beside every plant fact, plus pilots with groups they already know |
| Poor rural internet | The whole app also runs on a laptop |
| Weather damage | Sun shield now, tougher case next |
| A missed problem | Reports say they're for reference only, and high risk prompts an in-person check |

The five-year timeline, costs, SWOT and PESTLE analysis are in the [Project Plan](https://drive.google.com/file/d/1OC4DmfbKcseiF5CU-5XvMRemJ9M-VzKU/view?usp=sharing).

---

![Made for the Field](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/v2/10-designed-for-the-field.gif)

The person using this may be standing in a field with a phone in one hand. That shaped the design:

- **Answer first.** The diagnosis and next step come before any numbers or charts.
- **Plain words.** "Check this" and "What to do next," not model scores and jargon.
- **Works on a phone.** The menu becomes a row of icons, cards stack, and large photos shrink before upload.
- **Color is never the only clue.** Risk levels are always written out, and graph items also differ by shape.
- **The graph has a text version.** Everything in it can be reached from a menu and read as sentences.
- **Honest labels.** Simulated soil data says "simulated" wherever it appears.
- **Helpful errors.** A bad file gets "Try a JPG or PNG," not a crash.

![The dashboard and plant graph on a phone](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/v2/screens/phone.jpg)

---

![Challenges](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/v2/11-challenges.gif)

**Counting crowded pests.** The pest detector would either be too conservative and miss real pests, or overcount by detecting the same pest more than once across overlapping tiles. Getting the confidence threshold right took a lot of trial and error against real test photos. Photo size mattered too: the same picture gave 16 pests at 1600 pixels wide and 25 at full size, so the app now uses one size limit everywhere.

**Every diagnosis said "Unknown."** The label lookup was silently falling back to placeholder names, so nothing ever matched. Reading the labels straight from the model's own settings fixed it.

**Dark spots and busy backgrounds.** The overlay missed very dark spots and sometimes marked the background as diseased. Fixing one kept bringing back the other, so it took several rounds of tuning.

**Healthy plants called sick.** A label like "Healthy Tomato Plant" was read as the name of a disease. In a tool meant to prevent needless spraying, that was the most important bug to fix.

**A soil probe can't explain everything.** An early version of the graph linked damp soil to late blight. The sources say what matters is wet leaves and cool weather, which a soil probe can't measure. The app now asks the farmer to check for them.

---

![Accomplishments](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/v2/12-accomplishments.gif)

- **It's live.** Anyone can open a link and run both models and the graph, with nothing to install.
- **It explains itself.** A scan ends in reasons, steps and warnings, each with a source you can open.
- **It handles hard photos.** One of my main test images had 18 pests on a single plant, many overlapping or partly hidden. Getting close to that count is what validated all the tuning.
- **The PDF report.** I really love this one. If a farmer needs to send a quick report of their field to an agronomist or co-op, it saves them from typing up notes by hand.

---

![What I Learned](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/v2/13-what-i-learned.gif)

**Validate the problem first.** Hearing directly from SARE, the National Farmers Union, Teagasc, and FAIFA that pests, disease, and soil degradation were real ongoing concerns gave me confidence I was building toward something that actually mattered, not just a problem I assumed existed.

**Feedback creates ideas.** Hardware design definitely isn't my strong suit. Sharing a rough *CAMAURA* prototype with a feedback form brought questions about mounting and power, which gave me the idea for the extendable rod and solar panels in v2.

**A monitoring tool is only as good as the decisions it changes.** A pest count matters if it changes whether someone sprays. That's why every scan ends in a next step, and why the graph explains the reason behind it.

---

![Limitations](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/v2/14-limitations.gif)

1. **Soil readings are simulated.** The CAMAURA v2 probes aren't connected to the software yet, and the soil cut-offs are demo assumptions.
2. **The hardware hasn't been tested in a field.** Scans use uploaded photos, not photos from the mounted camera.
3. **Environmental benefits aren't measured yet.** That's the job of the pilot.
4. **I didn't train the models.** Both are public models. The disease model learned mostly from close-up leaves on plain backgrounds, so messy field photos may be harder for it, and it always picks from the crops and diseases it knows.
5. **Pest counts are estimates.** Crowded insects can be counted twice, and risk depends on the count, not the species. Real thresholds differ by pest and crop.
6. **The graph is still small.** It covers 8 kinds of pest, while the detector can name 102. When there are no facts for a pest, the app says so. An agronomist hasn't reviewed the facts yet.
7. **It's a guide, not an expert.** Reports are labeled "for field reference only, not a substitute for professional agronomic advice."

---

![What's Next](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/v2/15-whats-next.gif)

**Next for the software**
- Connect real soil probes, and add a leaf wetness sensor to fill the biggest gap the graph revealed
- Have agronomists review the plant facts, then add more pests and regions
- Set pest and soil thresholds for each crop
- Track how many treatments were avoided

**The five-year plan**

| Year | Focus | Environmental milestone |
|---|---|---|
| **1** | Finish the hardware and test with about 10 local farms | Measure pesticide, nitrogen and water use against usual practice |
| **2** | Partner with government programs | Publish the pilot results |
| **3** | Manufacture about 10,000 units a year, reach about 50 farms | Retrain the models on real field photos |
| **4** | Grow through agribusiness partners, about 30,000 units a year | Add savings tracking to the field report |
| **5** | About 200 farms on multiple continents | Report total pesticide, fertilizer and water saved |

---

![Run It Yourself](https://raw.githubusercontent.com/vlww/AURAfarming/main/devpost/v2/16-run-it-yourself.gif)

**The easy way:** https://aurafarming-demo.vercel.app

**On your own computer** (Python 3.11.5 to 3.14):

```bash
git clone https://github.com/vlww/AURAfarming.git
cd AURAfarming
python3 -m venv venv
source venv/bin/activate        # on Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Then open **http://127.0.0.1:5001**. Both models are included, so there's nothing else to download.

---

## Built With

| Area | Tools |
|---|---|
| **Computer vision** | YOLO11, MobileNetV2, SAHI slicing method, ONNX Runtime, OpenCV |
| **Knowledge graph** | Graphify, NetworkX, vis-network |
| **App and hosting** | Python, Flask, Jinja2, HTML, CSS, JavaScript, Chart.js, SQLite, Vercel |
| **Reports** | ReportLab |
| **Public models** | [yolo11s-pest-detection](https://huggingface.co/underdogquality/yolo11s-pest-detection), [mobilenet_v2 plant disease identification](https://huggingface.co/linkanjarad/mobilenet_v2_1.0_224-plant-disease-identification) (trained on PlantVillage) |

### References

- FAO, Pesticides use and trade 1990–2022: https://www.fao.org/statistics/highlights-archive/highlights-detail/pesticides-use-and-trade-1990-2022/en
- FAO, climate change and plant pests (2021), crop loss and cost figures: https://www.fao.org/newsroom/detail/Climate-change-fans-spread-of-pests-and-threatens-plants-and-crops-new-FAO-study/en
- US EPA, understanding global warming potentials: https://www.epa.gov/ghgemissions/understanding-global-warming-potentials
- Purdue University, as-needed pesticide use study (2021): https://www.purdue.edu/newsroom/releases/2021/Q4/as-needed-pesticide-use-brings-wild-bees,-increases-watermelon-yield-without-reducing-corn-profits.html
- Lassaletta et al., 50-year trends in nitrogen use efficiency, *Environmental Research Letters* (2014): https://ui.adsabs.harvard.edu/abs/2014ERL.....9j5011L
- Eos, "Half of nitrogen applied to crops is lost": https://eos.org/articles/index-suggests-that-half-of-nitrogen-applied-to-crops-is-lost
- FAO, The State of Food and Agriculture 2020 (water): https://www.fao.org/state-of-food-agriculture/2020/en/
- Plant graph: all 41 sources are listed in [plant_knowledge.json](https://github.com/vlww/AURAfarming/blob/main/plant_knowledge.json) and linked beside each fact in the app
