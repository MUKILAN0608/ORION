"""Programmatic domain family specs to expand ORION X taxonomy toward ~1000 canonical families."""

from __future__ import annotations

from typing import List, Sequence, Tuple

FamilySpec = Tuple[str, str, Sequence[str]]


def _spec(key: str, title: str, *keywords: str) -> FamilySpec:
    return (key, title, keywords)


def _slug(text: str) -> str:
    return "".join(c if c.isalnum() else "_" for c in text.lower()).strip("_")


def expansion_family_specs() -> List[FamilySpec]:
    """~620 additional families (dedupe against core+global at build time)."""
    rows: List[FamilySpec] = []

    def add(key: str, title: str, *kw: str) -> None:
        rows.append(_spec(key, title, *kw))

    # --- Medical & health (extended) ---
    medical = [
        ("sleep_medicine", "Sleep Medicine", "sleep apnea", "polysomnography", "insomnia"),
        ("sports_medicine_clinic", "Sports Medicine", "athlete injury", "return to play"),
        ("travel_medicine", "Travel Medicine", "tropical travel clinic", "vaccination travel"),
        ("occupational_medicine", "Occupational Medicine", "workplace exposure", "occupational health"),
        ("addiction_medicine", "Addiction Medicine", "substance use disorder", "opioid treatment"),
        ("pain_medicine", "Pain Medicine", "chronic pain", "neuropathic pain"),
        ("palliative_medicine", "Palliative Medicine", "hospice", "end of life care"),
        ("reproductive_medicine", "Reproductive Medicine", "ivf", "fertility clinic"),
        ("transplant_medicine", "Transplant Medicine", "organ transplant", "immunosuppression"),
        ("clinical_genetics", "Clinical Genetics", "genetic counseling clinic", "variant interpretation"),
        ("medical_genetics", "Medical Genetics", "hereditary disease", "genomic diagnosis"),
        ("laboratory_medicine", "Laboratory Medicine", "clinical laboratory", "lab automation"),
        ("transfusion_medicine", "Transfusion Medicine", "blood bank", "transfusion reaction"),
        ("hyperbaric_medicine", "Hyperbaric Medicine", "hyperbaric oxygen", "wound healing chamber"),
        ("bariatric_medicine", "Bariatric Medicine", "obesity treatment", "metabolic surgery"),
        ("hepatology", "Hepatology", "liver disease", "cirrhosis", "hepatic imaging"),
        ("proctology", "Proctology", "colorectal clinic", "anorectal disease"),
        ("otolaryngology_clinic", "Otolaryngology", "ent clinic", "hearing loss", "sinus disease"),
        ("urology_clinic", "Urology", "urologic oncology", "stone disease", "bladder"),
        ("neonatology", "Neonatology", "nicu", "premature infant", "neonatal ventilation"),
        ("adolescent_medicine", "Adolescent Medicine", "teen health", "adolescent psychiatry interface"),
        ("geriatric_psychiatry", "Geriatric Psychiatry", "dementia care", "elderly mental health"),
        ("forensic_pathology", "Forensic Pathology", "autopsy forensic", "cause of death investigation"),
        ("clinical_pharmacology", "Clinical Pharmacology", "drug interaction", "dose optimization"),
        ("nuclear_medicine_therapy", "Nuclear Medicine Therapy", "radiopharmaceutical", "theranostics"),
        ("interventional_radiology", "Interventional Radiology", "image guided procedure", "embolization"),
        ("vascular_surgery", "Vascular Surgery", "aneurysm repair", "peripheral artery disease"),
        ("cardiothoracic_surgery", "Cardiothoracic Surgery", "cabg", "lung resection"),
        ("plastic_surgery", "Plastic Surgery", "reconstructive surgery", "craniofacial"),
        ("oral_surgery", "Oral Surgery", "maxillofacial", "dental implant surgery"),
        ("audiology", "Audiology", "hearing aid", "cochlear implant mapping"),
        ("optometry", "Optometry", "refraction", "glaucoma screening primary"),
        ("chiropractic", "Chiropractic", "spinal manipulation", "musculoskeletal clinic"),
        ("naturopathy", "Naturopathic Medicine", "integrative naturopathic", "holistic clinic"),
        ("home_health", "Home Health", "remote patient visit", "home care monitoring"),
        ("hospice_care", "Hospice Care", "palliative home", "comfort care"),
        ("dental_hygiene", "Dental Hygiene", "periodontal hygiene", "prophylaxis"),
        ("orthodontics", "Orthodontics", "braces", "clear aligner"),
        ("prosthodontics", "Prosthodontics", "dental prosthesis", "denture"),
        ("endodontics", "Endodontics", "root canal", "dental pulp"),
        ("periodontics", "Periodontics", "gum disease", "periodontal surgery"),
    ]
    for item in medical:
        add(*item)

    # --- Engineering & manufacturing ---
    engineering = [
        ("mechatronics", "Mechatronics", "servo control", "embedded actuator"),
        ("instrumentation_engineering", "Instrumentation Engineering", "sensor calibration", "transducer"),
        ("mining_engineering", "Mining Engineering", "ore extraction", "mine safety"),
        ("petroleum_engineering", "Petroleum Engineering", "reservoir engineering", "drilling optimization"),
        ("metallurgical_engineering", "Metallurgical Engineering", "alloy design", "heat treatment metal"),
        ("ceramic_engineering", "Ceramic Engineering", "ceramic composite", "refractory material"),
        ("polymer_engineering", "Polymer Engineering", "polymer processing", "rheology polymer"),
        ("textile_engineering", "Textile Engineering", "fabric manufacturing", "weaving process"),
        ("packaging_engineering", "Packaging Engineering", "packaging design", "shelf life packaging"),
        ("reliability_engineering", "Reliability Engineering", "mtbf", "failure mode analysis"),
        ("safety_engineering", "Safety Engineering", "process safety", "hazop"),
        ("systems_engineering_defense", "Defense Systems Engineering", "systems of systems", "mission engineering"),
        ("naval_architecture", "Naval Architecture", "hull design", "ship stability"),
        ("offshore_engineering", "Offshore Engineering", "offshore platform", "subsea pipeline"),
        ("pipeline_engineering", "Pipeline Engineering", "pipeline integrity", "pigging inspection"),
        ("hvac_engineering", "HVAC Engineering", "building hvac", "thermal comfort"),
        ("fire_protection_engineering", "Fire Protection Engineering", "sprinkler design", "fire suppression"),
        ("acoustical_engineering", "Acoustical Engineering", "noise control", "room acoustics"),
        ("illumination_engineering", "Illumination Engineering", "lighting design", "luminous efficacy"),
        ("geotechnical_engineering", "Geotechnical Engineering", "slope stability", "foundation design"),
        ("traffic_safety", "Traffic Safety and Road Accident Analytics", "road accident", "crash severity", "traffic safety", "accident severity", "collision injury"),
        ("transportation_engineering", "Transportation Engineering", "traffic engineering", "highway design"),
        ("railway_engineering", "Railway Engineering", "track maintenance", "rail signaling"),
        ("bridge_engineering", "Bridge Engineering", "bridge health monitoring", "structural bridge"),
        ("tunnel_engineering", "Tunnel Engineering", "tunnel boring", "underground excavation"),
        ("dam_engineering", "Dam Engineering", "dam safety", "reservoir operation"),
        ("water_resources_engineering", "Water Resources Engineering", "irrigation design", "reservoir allocation"),
        ("environmental_engineering_site", "Environmental Engineering", "remediation design", "effluent treatment"),
        ("biomedical_engineering_devices", "Biomedical Device Engineering", "medical device design", "fda device"),
        ("tissue_engineering", "Tissue Engineering", "scaffold biomaterial", "organoid culture"),
        ("pharmaceutical_engineering", "Pharmaceutical Engineering", "tablet manufacturing", "gmp pharma"),
        ("food_engineering", "Food Engineering", "food process", "pasteurization"),
        ("brewing_engineering", "Brewing Engineering", "fermentation brewing", "brewery process"),
        ("cosmetic_formulation", "Cosmetic Formulation", "skincare formulation", "cosmetic stability"),
    ]
    for item in engineering:
        add(*item)

    # --- Computer science & AI ---
    cs_ai = [
        ("computer_vision_3d", "3D Computer Vision", "depth estimation", "point cloud segmentation"),
        ("video_understanding", "Video Understanding", "action recognition", "temporal video model"),
        ("audio_ml", "Audio Machine Learning", "speech enhancement", "audio event detection"),
        ("graph_neural_networks", "Graph Neural Networks", "gnn", "message passing neural"),
        ("reinforcement_learning_robotics", "Reinforcement Learning Robotics", "policy gradient robot", "sim2real rl"),
        ("federated_learning", "Federated Learning", "privacy preserving ml", "federated averaging"),
        ("differential_privacy_ml", "Differential Privacy ML", "dp sgd", "privacy budget"),
        ("explainable_ai", "Explainable AI", "shap", "model interpretability"),
        ("causal_ml", "Causal Machine Learning", "causal inference ml", "do calculus data"),
        ("neuromorphic_computing", "Neuromorphic Computing", "spiking neural", "neuromorphic chip"),
        ("edge_ai", "Edge AI", "on device inference", "tinyml"),
        ("mlops", "MLOps", "model monitoring production", "feature store mlops"),
        ("data_engineering", "Data Engineering", "etl pipeline", "data lakehouse"),
        ("stream_processing", "Stream Processing", "flink", "kafka streams analytics"),
        ("search_relevance", "Search Relevance", "learning to rank", "semantic search"),
        ("recommendation_systems", "Recommendation Systems", "collaborative filtering", "recommender"),
        ("computational_linguistics", "Computational Linguistics", "syntax parsing", "morphological analysis"),
        ("machine_translation", "Machine Translation", "neural mt", "low resource translation"),
        ("question_answering", "Question Answering", "reading comprehension", "open domain qa"),
        ("document_ai", "Document AI", "ocr layout", "document understanding"),
        ("tabular_deep_learning", "Tabular Deep Learning", "tabular transformer", "structured data ml"),
        ("time_series_deep_learning", "Time Series Deep Learning", "temporal fusion transformer", "deep forecasting"),
        ("anomaly_detection_ml", "Anomaly Detection", "unsupervised anomaly", "outlier detection production"),
        ("active_learning", "Active Learning", "query strategy", "label efficient learning"),
        ("self_supervised_learning", "Self Supervised Learning", "contrastive learning", "pretext task"),
        ("multimodal_fusion", "Multimodal Fusion", "vision language model", "cross modal retrieval"),
        ("generative_design", "Generative Design", "topology optimization generative", "cad generative"),
        ("digital_twin_manufacturing", "Digital Twin Manufacturing", "factory digital twin", "simulation twin"),
        ("blockchain_analytics", "Blockchain Analytics", "on chain analytics", "defi risk"),
        ("smart_contract_security", "Smart Contract Security", "solidity audit", "formal verification contract"),
        ("game_ai", "Game AI", "npc behavior", "procedural content generation"),
        ("adversarial_ml", "Adversarial Machine Learning", "adversarial example", "model robustness attack"),
        ("continual_learning", "Continual Learning", "catastrophic forgetting", "lifelong learning"),
        ("hyperparameter_optimization", "Hyperparameter Optimization", "bayesian optimization hpo", "automl"),
    ]
    for item in cs_ai:
        add(*item)

    # --- Business, finance, operations ---
    business = [
        ("accounts_payable_automation", "Accounts Payable Automation", "invoice processing", "ap automation"),
        ("treasury_management", "Treasury Management", "cash forecasting", "liquidity management"),
        ("trade_finance", "Trade Finance", "letter of credit", "supply chain finance"),
        ("insurance_underwriting", "Insurance Underwriting", "risk scoring policy", "underwriting automation"),
        ("insurance_claims", "Insurance Claims", "claims adjudication", "fraudulent claim detection"),
        ("reinsurance", "Reinsurance", "catastrophe modeling", "reinsurance treaty"),
        ("actuarial_science", "Actuarial Science", "mortality table", "actuarial reserving"),
        ("wealth_management", "Wealth Management", "portfolio advisory", "robo advisor"),
        ("payment_fraud", "Payment Fraud", "card not present fraud", "transaction fraud score"),
        ("credit_scoring", "Credit Scoring", "credit risk model", "default probability"),
        ("regtech", "RegTech", "regulatory reporting automation", "compliance monitoring"),
        ("procurement_analytics", "Procurement Analytics", "spend analytics", "supplier risk"),
        ("inventory_optimization", "Inventory Optimization", "safety stock", "inventory forecasting"),
        ("demand_sensing", "Demand Sensing", "short term demand", "sell in forecast"),
        ("price_optimization", "Price Optimization", "dynamic pricing retail", "revenue management"),
        ("customer_churn", "Customer Churn", "churn prediction", "retention modeling"),
        ("customer_lifetime_value", "Customer Lifetime Value", "clv model", "cohort value"),
        ("market_mix_modeling", "Marketing Mix Modeling", "mmm attribution", "media uplift"),
        ("hr_analytics", "HR Analytics", "employee attrition", "workforce planning"),
        ("recruiting_ai", "Recruiting AI", "resume screening", "candidate matching"),
        ("real_estate_analytics", "Real Estate Analytics", "property valuation avm", "cap rate model"),
        ("construction_cost_estimation", "Construction Cost Estimation", "quantity surveying", "cost overrun"),
        ("facility_management", "Facility Management", "building maintenance", "cmms facility"),
        ("fleet_management", "Fleet Management", "vehicle telematics", "fleet routing"),
        ("last_mile_delivery", "Last Mile Delivery", "delivery route optimization", "courier dispatch"),
        ("warehouse_robotics", "Warehouse Robotics", "amr warehouse", "pick path optimization"),
        ("franchise_operations", "Franchise Operations", "franchise compliance", "store audit franchise"),
        ("hospitality_revenue", "Hospitality Revenue", "hotel revenue management", "occupancy forecast"),
        ("restaurant_operations", "Restaurant Operations", "kitchen throughput", "menu engineering"),
        ("gaming_monetization", "Gaming Monetization", "player ltv game", "in app purchase model"),
    ]
    for item in business:
        add(*item)

    # --- Agriculture, food, environment ---
    agri_env = [
        ("precision_livestock", "Precision Livestock", "cattle health monitoring", "livestock wearable"),
        ("aquaculture", "Aquaculture", "fish farm", "shrimp farming"),
        ("hydroponics", "Hydroponics", "vertical farm", "nutrient film technique"),
        ("aquaponics", "Aquaponics", "fish vegetable system", "aquaponic greenhouse"),
        ("soil_carbon", "Soil Carbon", "carbon sequestration soil", "regenerative agriculture"),
        ("crop_disease", "Crop Disease Detection", "plant pathology vision", "leaf disease classifier"),
        ("pest_detection", "Pest Detection", "insect trap vision", "integrated pest management"),
        ("irrigation_scheduling", "Irrigation Scheduling", "deficit irrigation", "soil moisture scheduling"),
        ("wine_viticulture", "Viticulture", "grape quality", "terroir modeling"),
        ("coffee_production", "Coffee Production", "coffee cherry", "roast profile"),
        ("cocoa_supply_chain", "Cocoa Supply Chain", "cocoa traceability", "fair trade cocoa"),
        ("fisheries_management", "Fisheries Management", "fish stock assessment", "bycatch reduction"),
        ("wildlife_conservation", "Wildlife Conservation", "camera trap", "species monitoring"),
        ("forest_management", "Forest Management", "forest inventory lidar", "timber harvest planning"),
        ("wildfire_management", "Wildfire Management", "fire spread model", "fuel treatment"),
        ("coastal_erosion", "Coastal Erosion", "shoreline retreat", "coastal protection"),
        ("wetland_restoration", "Wetland Restoration", "wetland monitoring", "habitat restoration"),
        ("urban_forestry", "Urban Forestry", "city tree canopy", "urban green infrastructure"),
        ("circular_economy", "Circular Economy", "waste valorization", "material recovery"),
        ("esg_reporting", "ESG Reporting", "sustainability disclosure", "carbon accounting scope"),
    ]
    for item in agri_env:
        add(*item)

    # --- Science & research (extended) ---
    science = [
        ("astrobiology", "Astrobiology", "biosignature", "extremophile space"),
        ("planetary_geology", "Planetary Geology", "martian geology", "impact crater"),
        ("stellar_astronomy", "Stellar Astronomy", "stellar evolution", "spectroscopy star"),
        ("galactic_astronomy", "Galactic Astronomy", "milky way structure", "galactic dynamics"),
        ("cosmology", "Cosmology", "dark energy", "cmb analysis"),
        ("radio_astronomy", "Radio Astronomy", "radio interferometry", "pulsar timing"),
        ("space_weather", "Space Weather", "solar flare", "geomagnetic storm"),
        ("paleontology", "Paleontology", "fossil record", "dinosaur excavation"),
        ("stratigraphy", "Stratigraphy", "sedimentary layer", "geologic timescale"),
        ("mineralogy", "Mineralogy", "crystal structure mineral", "ore mineralogy"),
        ("petrology", "Petrology", "igneous rock", "metamorphic petrology"),
        ("speleology", "Speleology", "cave mapping", "karst hydrology"),
        ("glaciology", "Glaciology", "ice sheet model", "glacier retreat"),
        ("permafrost", "Permafrost Science", "thaw lake", "permafrost carbon"),
        ("limnology", "Limnology", "lake chemistry", "algal bloom lake"),
        ("ichthyology", "Ichthyology", "fish population", "fisheries ichthyology"),
        ("herpetology", "Herpetology", "reptile ecology", "amphibian decline"),
        ("ornithology", "Ornithology", "bird migration", "avian survey"),
        ("mammalogy", "Mammalogy", "mammal tracking", "population ecology mammal"),
        ("ethology", "Ethology", "animal behavior", "behavioral ecology"),
        ("phylogenetics", "Phylogenetics", "phylogenetic tree", "molecular clock"),
        ("epigenetics", "Epigenetics", "dna methylation", "chromatin regulation"),
        ("transcriptomics", "Transcriptomics", "rna seq", "single cell rna"),
        ("spatial_transcriptomics", "Spatial Transcriptomics", "spatial omics", "tissue transcript map"),
        ("single_cell_genomics", "Single Cell Genomics", "scrna clustering", "cell atlas"),
        ("metagenomics", "Metagenomics", "microbiome shotgun", "environmental dna"),
        ("glycobiology", "Glycobiology", "glycoprotein", "glycan array"),
        ("lipid_signaling", "Lipid Signaling", "bioactive lipid", "lipid mediator"),
        ("stem_cell_research", "Stem Cell Research", "ips cell", "differentiation protocol"),
        ("regenerative_medicine_research", "Regenerative Medicine Research", "tissue scaffold research", "organ regeneration"),
        ("cryobiology", "Cryobiology", "cryopreservation", "vitrification cells"),
        ("biomechanics_research", "Biomechanics Research", "gait analysis lab", "musculoskeletal modeling"),
        ("psychophysics", "Psychophysics", "perception threshold", "signal detection theory"),
        ("cognitive_neuroscience", "Cognitive Neuroscience", "fmri cognition", "working memory neural"),
        ("social_neuroscience", "Social Neuroscience", "social brain", "empathy neural"),
        ("behavioral_economics", "Behavioral Economics", "nudge theory", "prospect theory experiment"),
        ("econometrics", "Econometrics", "panel data econometrics", "instrumental variable"),
    ]
    for item in science:
        add(*item)

    # --- Programmatic combinatorial expansions (disciplines × application) ---
    disciplines = [
        "geospatial", "robotic", "semantic", "computational", "clinical", "environmental",
        "industrial", "financial", "maritime", "aerial", "underground", "urban", "rural",
        "molecular", "cellular", "epidemiologic", "statistical", "probabilistic",
    ]
    applications = [
        "monitoring", "forecasting", "diagnostics", "optimization", "control",
        "inspection", "mapping", "tracking", "scheduling", "planning",
        "risk_assessment", "quality_assurance", "surveillance", "characterization",
    ]
    seen_combo = {r[0] for r in rows}
    target = 650

    for d in disciplines:
        for a in applications:
            if len(rows) >= target:
                break
            key = _slug(f"{d}_{a}")
            if key in seen_combo or len(key) < 6:
                continue
            title = f"{d.replace('_', ' ').title()} {a.replace('_', ' ').title()}"
            add(key, title, d, a, f"{d} {a}")
            seen_combo.add(key)
        if len(rows) >= target:
            break

    # Fill to target with sector × modality pairs
    sectors = [
        "mining", "oil", "gas", "solar", "wind", "nuclear", "rail", "aviation_mro",
        "semiconductor", "battery", "automotive", "aerospace", "defense", "space",
        "telecom", "utility", "insurance", "banking", "pharma", "biotech",
        "hospital", "clinic", "university", "museum", "stadium", "port", "airport",
        "refinery", "chemical_plant", "datacenter", "warehouse", "retail_store",
    ]
    modalities = [
        "predictive_maintenance", "anomaly_detection", "digital_twin", "computer_vision",
        "sensor_fusion", "process_control", "safety_analytics", "emissions_monitoring",
        "asset_tracking", "workforce_safety", "cyber_resilience", "energy_optimization",
    ]
    for s in sectors:
        for m in modalities:
            if len(rows) >= target:
                break
            key = _slug(f"{s}_{m}")
            if key in seen_combo:
                continue
            title = f"{s.replace('_', ' ').title()} {m.replace('_', ' ').title()}"
            add(key, title, s, m)
            seen_combo.add(key)
        if len(rows) >= target:
            break

    return rows
