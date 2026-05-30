#!/usr/bin/env python3
"""Generate config/orion_x_global_domain_taxonomy.py — world-scale canonical domain families."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Tuple

FamilySpec = Tuple[str, str, Sequence[str]]


def _spec(key: str, title: str, *keywords: str) -> FamilySpec:
    return (key, title, keywords)


def _specs(*rows: FamilySpec) -> List[FamilySpec]:
    return list(rows)


# World-scale taxonomy: sciences, industries, professions, technologies.
# Each row: (registry_key, human_title, keyword1, keyword2, ...)
GLOBAL_DOMAIN_SPECS: List[FamilySpec] = [
    *_specs(
        _spec("particle_physics", "Particle Physics", "hadron", "collider", "quantum field"),
        _spec("nuclear_physics", "Nuclear Physics", "fission", "reactor physics", "radiation"),
        _spec("condensed_matter_physics", "Condensed Matter Physics", "superconductor", "semiconductor physics"),
        _spec("optics_photonics", "Optics and Photonics", "laser", "photonic", "fiber optic"),
        _spec("acoustics_physics", "Acoustics", "ultrasound", "sonar physics", "vibration"),
        _spec("fluid_dynamics", "Fluid Dynamics", "cfd", "turbulence", "aerodynamics"),
        _spec("thermodynamics_engineering", "Thermodynamics", "heat transfer", "thermal systems"),
        _spec("plasma_physics", "Plasma Physics", "fusion plasma", "magnetohydrodynamics"),
        _spec("geophysics", "Geophysics", "seismology", "geomagnetism", "gravimetry"),
        _spec("atmospheric_science", "Atmospheric Science", "meteorology", "numerical weather"),
        _spec("oceanography", "Oceanography", "physical oceanography", "ocean circulation"),
        _spec("hydrology", "Hydrology", "watershed", "streamflow modeling", "groundwater"),
        _spec("ecology", "Ecology", "ecosystem", "biodiversity", "species distribution"),
        _spec("microbiology", "Microbiology", "bacteria", "microbial", "pathogen"),
        _spec("genetics", "Genetics", "genome", "heredity", "genetic variation"),
        _spec("immunology", "Immunology", "antibody", "vaccine", "immune response"),
        _spec("neurobiology", "Neurobiology", "synapse", "neuron", "brain circuit"),
        _spec("botany", "Botany", "plant science", "flora", "photosynthesis"),
        _spec("zoology", "Zoology", "animal science", "wildlife biology"),
        _spec("entomology", "Entomology", "insect", "pest ecology"),
        _spec("mycology", "Mycology", "fungal", "mushroom", "mycorrhiza"),
        _spec("virology", "Virology", "virus", "viral load", "epidemic virus"),
        _spec("parasitology", "Parasitology", "parasite", "tropical disease"),
        _spec("analytical_chemistry", "Analytical Chemistry", "chromatography", "mass spectrometry"),
        _spec("organic_chemistry", "Organic Chemistry", "synthesis", "molecular organic"),
        _spec("inorganic_chemistry", "Inorganic Chemistry", "catalysis", "coordination compound"),
        _spec("biochemistry", "Biochemistry", "enzyme", "metabolism", "protein folding"),
        _spec("pharmacology", "Pharmacology", "drug mechanism", "pharmacokinetics"),
        _spec("toxicology", "Toxicology", "toxin", "exposure assessment", "poison"),
        _spec("epidemiology", "Epidemiology", "cohort study", "incidence", "prevalence"),
        _spec("cardiology", "Cardiology", "heart disease", "ecg", "cardiac imaging"),
        _spec("oncology", "Oncology", "cancer treatment", "tumor", "chemotherapy"),
        _spec("neurology", "Neurology", "stroke", "epilepsy", "neurological disorder"),
        _spec("psychiatry", "Psychiatry", "mental disorder", "psychiatric", "depression"),
        _spec("pediatrics", "Pediatrics", "child health", "neonatal", "pediatric"),
        _spec("geriatrics", "Geriatrics", "elderly care", "aging health"),
        _spec("obstetrics_gynecology", "Obstetrics and Gynecology", "pregnancy", "maternal health"),
        _spec("orthopedics", "Orthopedics", "bone fracture", "joint replacement"),
        _spec("ophthalmology", "Ophthalmology", "retina", "glaucoma", "eye disease"),
        _spec("dermatology", "Dermatology", "skin lesion", "dermatoscopy"),
        _spec("anesthesiology", "Anesthesiology", "anesthesia", "pain management perioperative"),
        _spec("emergency_medicine", "Emergency Medicine", "trauma bay", "triage emergency"),
        _spec("intensive_care", "Intensive Care Medicine", "icu", "ventilator", "sepsis"),
        _spec("infectious_disease", "Infectious Disease", "antimicrobial", "outbreak clinic"),
        _spec("nephrology", "Nephrology", "kidney disease", "dialysis", "renal"),
        _spec("pulmonology", "Pulmonology", "lung disease", "respiratory therapy"),
        _spec("gastroenterology", "Gastroenterology", "endoscopy", "liver disease", "gi tract"),
        _spec("endocrinology", "Endocrinology", "diabetes", "hormone", "thyroid"),
        _spec("rheumatology", "Rheumatology", "arthritis", "autoimmune joint"),
        _spec("hematology", "Hematology", "blood disorder", "leukemia", "coagulation"),
        _spec("pathology", "Pathology", "histology", "autopsy", "disease mechanism"),
        _spec("radiation_oncology", "Radiation Oncology", "radiotherapy", "dosimetry"),
        _spec("physical_therapy", "Physical Therapy", "rehabilitation", "mobility therapy"),
        _spec("occupational_therapy", "Occupational Therapy", "adl", "workplace rehab"),
        _spec("speech_language_pathology", "Speech Language Pathology", "aphasia", "speech therapy"),
        _spec("dentistry", "Dentistry", "dental imaging", "orthodontics", "oral health"),
        _spec("nursing_informatics", "Nursing Informatics", "nursing workflow", "bedside care"),
        _spec("public_health", "Public Health", "population health", "health promotion"),
        _spec("occupational_health", "Occupational Health", "workplace exposure", "industrial hygiene"),
        _spec("civil_engineering", "Civil Engineering", "bridge design", "structural engineering"),
        _spec("mechanical_engineering", "Mechanical Engineering", "hvac mechanical", "machine design"),
        _spec("electrical_engineering", "Electrical Engineering", "power electronics", "motor control"),
        _spec("chemical_engineering", "Chemical Engineering", "process plant", "reactor design"),
        _spec("biomedical_engineering", "Biomedical Engineering", "medical device", "biomechanics"),
        _spec("environmental_engineering", "Environmental Engineering", "remediation", "pollution control"),
        _spec("aerospace_engineering", "Aerospace Engineering", "airframe", "orbital mechanics"),
        _spec("marine_engineering", "Marine Engineering", "ship design", "propeller"),
        _spec("mining_engineering", "Mining Engineering", "ore extraction", "mine planning"),
        _spec("petroleum_engineering", "Petroleum Engineering", "reservoir engineering", "drilling"),
        _spec("industrial_engineering", "Industrial Engineering", "lean manufacturing", "ergonomics"),
        _spec("systems_engineering", "Systems Engineering", "requirements", "systems integration"),
        _spec("software_engineering", "Software Engineering", "software architecture", "devsecops"),
        _spec("data_engineering", "Data Engineering", "etl", "data pipeline", "data warehouse"),
        _spec("database_systems", "Database Systems", "sql", "query optimization", "distributed database"),
        _spec("computer_graphics", "Computer Graphics", "rendering", "ray tracing", "gpu graphics"),
        _spec("human_computer_interaction", "Human Computer Interaction", "ux research", "usability"),
        _spec("distributed_systems", "Distributed Systems", "consensus", "microservices", "raft"),
        _spec("compiler_design", "Compiler Design", "parser", "llvm", "code generation"),
        _spec("operating_systems", "Operating Systems", "kernel", "scheduling", "virtual memory"),
        _spec("information_security_academic", "Information Security Research", "cryptography", "privacy"),
        _spec("machine_learning_theory", "Machine Learning Theory", "generalization", "optimization ml"),
        _spec("computer_vision_research", "Computer Vision Research", "object detection research"),
        _spec("natural_language_processing", "Natural Language Processing", "nlp research", "language model"),
        _spec("speech_technology", "Speech Technology", "asr", "tts", "speaker recognition"),
        _spec("recommender_systems", "Recommender Systems", "collaborative filtering", "ranking"),
        _spec("graph_machine_learning", "Graph Machine Learning", "gnn", "graph neural"),
        _spec("time_series_ml", "Time Series Machine Learning", "temporal forecasting ml"),
        _spec("explainable_ai", "Explainable AI", "xai", "interpretability", "shap"),
        _spec("federated_analytics", "Federated Analytics", "privacy preserving ml"),
        _spec("accounting", "Accounting", "audit", "ledger", "financial reporting"),
        _spec("econometrics", "Econometrics", "regression economics", "causal inference econ"),
        _spec("macroeconomics", "Macroeconomics", "gdp", "inflation modeling", "monetary policy"),
        _spec("microeconomics", "Microeconomics", "supply demand", "market equilibrium"),
        _spec("marketing_science", "Marketing Science", "customer analytics", "brand", "attribution"),
        _spec("operations_research", "Operations Research", "linear programming", "scheduling optimization"),
        _spec("project_management", "Project Management", "critical path", "resource allocation project"),
        _spec("entrepreneurship", "Entrepreneurship", "startup", "venture", "innovation business"),
        _spec("international_trade", "International Trade", "tariff", "export import", "trade flow"),
        _spec("development_economics", "Development Economics", "poverty", "microfinance"),
        _spec("urban_economics", "Urban Economics", "housing market", "urban growth"),
        _spec("sociology", "Sociology", "social network society", "inequality", "survey sociology"),
        _spec("political_science", "Political Science", "election", "governance", "policy analysis"),
        _spec("anthropology", "Anthropology", "ethnography", "cultural anthropology"),
        _spec("psychology", "Psychology", "cognitive psychology", "behavioral experiment"),
        _spec("linguistics", "Linguistics", "phonetics", "syntax", "semantics"),
        _spec("philosophy", "Philosophy", "ethics", "logic", "epistemology"),
        _spec("history", "History", "archival", "historical analysis", "digital history"),
        _spec("geography", "Geography", "human geography", "spatial analysis"),
        _spec("demography", "Demography", "population census", "fertility", "migration"),
        _spec("criminology", "Criminology", "crime prediction", "forensic social"),
        _spec("education_science", "Education Science", "pedagogy", "learning science"),
        _spec("library_science", "Library Science", "cataloging", "information retrieval library"),
        _spec("journalism", "Journalism", "news analytics", "fact checking", "media literacy"),
        _spec("film_studies", "Film Studies", "cinema", "video production", "post production"),
        _spec("music_technology", "Music Technology", "audio production", "music information retrieval"),
        _spec("fashion_technology", "Fashion Technology", "apparel design", "textile innovation"),
        _spec("architecture", "Architecture", "building design", "urban design", "bim architecture"),
        _spec("interior_design", "Interior Design", "spatial design", "lighting design"),
        _spec("landscape_architecture", "Landscape Architecture", "landscape planning", "green space"),
        _spec("forestry", "Forestry", "forest management", "timber", "silviculture"),
        _spec("fisheries", "Fisheries Science", "fish stock", "aquaculture fisheries"),
        _spec("soil_science", "Soil Science", "soil carbon", "agronomy soil"),
        _spec("food_science", "Food Science", "food chemistry", "sensory analysis"),
        _spec("wine_viticulture", "Viticulture", "grape", "winery", "fermentation wine"),
        _spec("coffee_agribusiness", "Coffee Production", "coffee bean", "roasting"),
        _spec("poultry_science", "Poultry Science", "broiler", "egg production"),
        _spec("dairy_science", "Dairy Science", "milk production", "cattle dairy"),
        _spec("horse_equine", "Equine Science", "horse health", "equestrian"),
        _spec("wildlife_conservation", "Wildlife Conservation", "endangered species", "habitat"),
        _spec("national_parks", "Park Management", "conservation area", "ranger"),
        _spec("renewable_solar", "Solar Energy", "photovoltaic", "solar farm", "inverter"),
        _spec("renewable_wind", "Wind Energy", "wind turbine", "offshore wind"),
        _spec("renewable_hydro", "Hydropower", "dam", "turbine hydro", "reservoir"),
        _spec("battery_storage", "Battery Storage", "lithium ion", "grid battery", "bms"),
        _spec("hydrogen_energy", "Hydrogen Energy", "electrolyzer", "fuel cell", "green hydrogen"),
        _spec("carbon_capture", "Carbon Capture", "ccs", "co2 sequestration", "direct air capture"),
        _spec("electric_vehicles", "Electric Vehicles", "ev charging", "battery ev", "motor inverter"),
        _spec("urban_transit", "Urban Transit", "bus rapid transit", "metro operations"),
        _spec("highway_engineering", "Highway Engineering", "pavement", "traffic engineering"),
        _spec("bridge_engineering", "Bridge Engineering", "span", "bridge monitoring"),
        _spec("tunnel_engineering", "Tunnel Engineering", "tbm", "tunnel ventilation"),
        _spec("port_operations", "Port Operations", "container terminal", "crane scheduling"),
        _spec("airport_operations", "Airport Operations", "ground handling", "baggage system"),
        _spec("space_systems", "Space Systems", "satellite operations", "mission control space"),
        _spec("planetary_science", "Planetary Science", "mars rover", "lunar", "planetary geology"),
        _spec("astrobiology", "Astrobiology", "exobiology", "life detection space"),
        _spec("cosmology", "Cosmology", "dark matter", "cmb", "galaxy formation"),
        _spec("meteoritics", "Meteoritics", "meteorite", "asteroid mining"),
        _spec("library_archives", "Digital Archives", "digitization", "preservation archive"),
        _spec("museum_curation", "Museum Curation", "artifact", "exhibit", "collection management"),
        _spec("tourism_management", "Tourism Management", "destination", "visitor flow"),
        _spec("event_management", "Event Management", "conference", "festival operations"),
        _spec("sports_analytics", "Sports Analytics", "player tracking", "match analysis"),
        _spec("fitness_technology", "Fitness Technology", "wearable fitness", "workout app"),
        _spec("esports_management", "Esports Management", "tournament", "team analytics esports"),
        _spec("luxury_retail", "Luxury Retail", "luxury brand", "high end retail"),
        _spec("ecommerce", "E Commerce", "online store", "checkout", "cart abandonment"),
        _spec("marketplace_platforms", "Marketplace Platforms", "two sided market", "seller buyer"),
        _spec("payments_fintech", "Payments Technology", "payment gateway", "fraud payment"),
        _spec("lending_credit", "Lending and Credit", "credit scoring", "loan origination"),
        _spec("wealth_management", "Wealth Management", "portfolio advisory", "robo advisor"),
        _spec("commodity_trading", "Commodity Trading", "commodity risk", "futures"),
        _spec("reinsurance", "Reinsurance", "catastrophe bond", "risk transfer"),
        _spec("pension_actuarial", "Pension Actuarial", "retirement fund", "longevity risk"),
        _spec("tax_compliance", "Tax Compliance", "tax audit", "transfer pricing"),
        _spec("anti_money_laundering", "Anti Money Laundering", "aml", "kyc", "sanctions screening"),
        _spec("export_control", "Export Control", "trade compliance", "dual use"),
        _spec("immigration_systems", "Immigration Case Management", "visa", "border processing"),
        _spec("election_systems", "Election Systems", "voting", "ballot", "election integrity"),
        _spec("disaster_recovery", "Disaster Recovery", "business continuity", "failover dr"),
        _spec("humanitarian_logistics", "Humanitarian Logistics", "relief supply", "ngo operations"),
        _spec("peacekeeping", "Peacekeeping Operations", "conflict monitoring", "un operations"),
        _spec("intelligence_analysis", "Intelligence Analysis", "osint", "geopolitical risk"),
        _spec("surveillance_systems", "Surveillance Systems", "cctv analytics", " perimeter security"),
        _spec("fire_protection", "Fire Protection Engineering", "fire detection", "sprinkler"),
        _spec("flood_risk", "Flood Risk Management", "flood model", "levee", "inundation"),
        _spec("wildfire_management", "Wildfire Management", "fire spread", "wildfire detection"),
        _spec("drought_management", "Drought Management", "drought index", "water scarcity"),
        _spec("desalination", "Desalination", "reverse osmosis plant", "brine"),
        _spec("waste_to_energy", "Waste to Energy", "incineration", "landfill gas"),
        _spec("recycling_automation", "Recycling Automation", "waste sorting", "recyclable"),
        _spec("circular_economy", "Circular Economy", "reuse", "lifecycle assessment"),
        _spec("biodiversity_monitoring", "Biodiversity Monitoring", "camera trap", "bioacoustics"),
        _spec("coral_reef", "Coral Reef Science", "reef health", "bleaching"),
        _spec("polar_science", "Polar Science", "arctic", "antarctic", "sea ice"),
        _spec("glaciology", "Glaciology", "glacier", "ice sheet", "crevasse"),
        _spec("speleology", "Cave Science", "karst", "cave monitoring"),
        _spec("speleotherapy", "Speleotherapy", "cave therapy", "underground air"),
        _spec("volcanology", "Volcanology", "volcano", "lava", "eruption forecast"),
        _spec("tsunami_warning", "Tsunami Warning", "tsunami", "coastal alert"),
        _spec("metallurgy", "Metallurgy", "alloy", "heat treatment metal", "smelting"),
        _spec("ceramics_materials", "Ceramics Engineering", "ceramic", "kiln", "refractory"),
        _spec("polymer_science", "Polymer Science", "polymer", "composite material", "plastics"),
        _spec("nanotechnology", "Nanotechnology", "nanoparticle", "nanomaterial", "nano fabrication"),
        _spec("mems", "MEMS", "microelectromechanical", "sensor mems"),
        _spec("photovoltaics_materials", "Photovoltaic Materials", "perovskite solar", "silicon pv"),
        _spec("battery_materials", "Battery Materials", "cathode", "anode", "solid electrolyte"),
        _spec("additive_manufacturing", "Additive Manufacturing", "3d printing", "metal am", "sintering"),
        _spec("quality_engineering", "Quality Engineering", "six sigma", "spc", "defect rate"),
        _spec("reliability_engineering", "Reliability Engineering", "mtbf", "failure analysis"),
        _spec("maintenance_engineering", "Maintenance Engineering", "cmms", "preventive maintenance"),
        _spec("supply_chain_planning", "Supply Chain Planning", "s&op", "demand planning"),
        _spec("procurement_analytics", "Procurement Analytics", "supplier selection", "rfp"),
        _spec("vendor_management", "Vendor Management", "sla vendor", "third party risk"),
        _spec("facilities_management", "Facilities Management", "work order", "building ops"),
        _spec("real_time_location", "Real Time Location Systems", "rtls", "indoor positioning"),
        _spec("gis_urban_planning", "Urban Planning GIS", "zoning", "land use planning"),
        _spec("cadastral_surveying", "Cadastral Surveying", "boundary survey", "parcel"),
        _spec("photogrammetry", "Photogrammetry", "orthophoto", "stereo imagery"),
        _spec("lidar_mapping", "LiDAR Mapping", "point cloud", "lidar survey"),
        _spec("hyperspectral_imaging", "Hyperspectral Imaging", "spectral unmixing", "remote sensing hyperspectral"),
        _spec("thermal_imaging", "Thermal Imaging", "infrared camera", "heat signature"),
        _spec("medical_devices", "Medical Devices", "implant", "wearable medical", "fda device"),
        _spec("clinical_trials", "Clinical Trials", "randomized trial", "protocol clinical"),
        _spec("regulatory_affairs", "Regulatory Affairs", "regulatory submission", "compliance pharma"),
        _spec("medical_coding", "Medical Coding", "icd", "billing codes", "ehr coding"),
        _spec("telemedicine", "Telemedicine", "remote consultation", "virtual care"),
        _spec("pharmacy_operations", "Pharmacy Operations", "dispensing", "formulary"),
        _spec("blood_bank", "Blood Bank", "transfusion", "donor blood"),
        _spec("organ_transplant", "Organ Transplant", "transplant matching", "organ procurement"),
        _spec("prosthetics_orthotics", "Prosthetics and Orthotics", "prosthetic limb", "orthotic"),
        _spec("hearing_aids", "Hearing Aids", "cochlear", "audiology device"),
        _spec("dental_implants", "Dental Implants", "implant dentistry", "oral surgery"),
        _spec("veterinary_surgery", "Veterinary Surgery", "animal surgery", "vet clinic"),
        _spec("plant_pathology", "Plant Pathology", "crop pathogen", "blight"),
        _spec("entomology_agriculture", "Agricultural Entomology", "integrated pest management", "ipm"),
        _spec("precision_livestock", "Precision Livestock", "cattle monitoring", "livestock sensor"),
        _spec("greenhouse_automation", "Greenhouse Automation", "climate control greenhouse", "hydroponic"),
        _spec("aquaponics", "Aquaponics", "fish plant system", "recirculating aquaculture"),
        _spec("beekeeping", "Apiculture", "beehive", "pollinator health"),
        _spec("forensic_science", "Forensic Science", "forensic lab", "crime scene"),
        _spec("forensic_accounting", "Forensic Accounting", "fraud investigation finance"),
        _spec("digital_forensics", "Digital Forensics", "disk forensics", "mobile forensics"),
        _spec("ballistics", "Ballistics", "firearm trace", "gunshot residue"),
        _spec("document_forensics", "Document Forensics", "handwriting", "forgery detection"),
        _spec("voice_forensics", "Voice Forensics", "speaker verification forensic"),
        _spec("maritime_law", "Maritime Law", "shipping law", "admiralty"),
        _spec("intellectual_property", "Intellectual Property", "patent", "trademark", "ip litigation"),
        _spec("environmental_law", "Environmental Law", "environmental compliance legal"),
        _spec("human_rights", "Human Rights Analytics", "human rights monitoring"),
        _spec("child_protection", "Child Protection", "child safety", "welfare case"),
        _spec("social_work", "Social Work Case Management", "caseworker", "benefits eligibility"),
        _spec("nonprofit_operations", "Nonprofit Operations", "donor", "grant management", "ngo"),
        _spec("religious_studies", "Religious Studies", "theology", "faith community"),
        _spec("military_logistics", "Military Logistics", "defense supply", "deployment logistics"),
        _spec("unmanned_ground", "Unmanned Ground Vehicles", "ugv", "ground robot military"),
        _spec("electronic_warfare", "Electronic Warfare", "ew", "jamming", "sigint"),
        _spec("radar_systems", "Radar Systems", "sar radar", "phased array"),
        _spec("sonar_systems", "Sonar Systems", "active sonar", "passive sonar"),
        _spec("signal_processing", "Signal Processing", "dsp", "fourier", "filter design"),
        _spec("control_systems", "Control Systems", "pid", "state space", "feedback control"),
        _spec("instrumentation", "Instrumentation Engineering", "sensor calibration", "daq"),
        _spec("metrology", "Metrology", "measurement standard", "calibration lab"),
        _spec("packaging_engineering", "Packaging Engineering", "packaging design", "shelf life"),
        _spec("food_processing", "Food Processing", "food plant", "pasteurization"),
        _spec("beverage_production", "Beverage Production", "bottling line", "brewery process"),
        _spec("cold_chain", "Cold Chain Logistics", "refrigerated transport", "temperature monitoring"),
        _spec("hospitality_housekeeping", "Hospitality Housekeeping", "hotel operations", "room turnover"),
        _spec("restaurant_operations", "Restaurant Operations", "kitchen ops", "qsr"),
        _spec("airline_operations", "Airline Operations", "crew scheduling", "airline disruption"),
        _spec("crew_resource", "Crew Resource Management", "pilot scheduling", "fatigue risk"),
        _spec("rail_signaling", "Rail Signaling", "interlocking", "positive train control"),
        _spec("pipeline_operations", "Pipeline Operations", "pipeline scada", "pigging"),
        _spec("refinery_operations", "Refinery Operations", "distillation", "refinery turnaround"),
        _spec("chemical_plant", "Chemical Plant Operations", "batch process", "hazop"),
        _spec("pharma_manufacturing", "Pharmaceutical Manufacturing", "gmp", "batch record pharma"),
        _spec("semiconductor_fab_ops", "Semiconductor Fab Operations", "wafer fab", "yield engineering"),
        _spec("automotive_manufacturing", "Automotive Manufacturing", "assembly line auto", "paint shop"),
        _spec("aerospace_mro", "Aerospace MRO", "aircraft maintenance", "mro planning"),
        _spec("shipbuilding", "Shipbuilding", "hull construction", "shipyard"),
        _spec("construction_safety", "Construction Safety", "construction site safety", "osha construction"),
        _spec("mining_safety", "Mining Safety", "mine safety", "roof fall"),
        _spec("oilfield_services", "Oilfield Services", "well logging", "fracturing"),
        _spec("geothermal_energy", "Geothermal Energy", "geothermal plant", "heat pump geo"),
        _spec("biomass_energy", "Biomass Energy", "biogas", "biomass boiler"),
        _spec("tidal_energy", "Tidal Energy", "tidal turbine", "marine energy"),
        _spec("wave_energy", "Wave Energy", "wave converter", "ocean energy"),
        _spec("microgrid", "Microgrid", "island grid", "distributed energy resource"),
        _spec("transmission_grid", "Transmission Grid", "high voltage", "grid stability"),
        _spec("distribution_grid", "Distribution Grid", "feeder", "outage management"),
        _spec("smart_meter", "Smart Metering", "ami", "meter data management"),
        _spec("water_distribution", "Water Distribution", "water network", "pressure zone"),
        _spec("sewer_systems", "Sewer Systems", "wastewater network", "sewer overflow"),
        _spec("stormwater", "Stormwater Management", "storm drain", "bmp stormwater"),
        _spec("air_quality_monitoring", "Air Quality Monitoring", "aqi", "pm10", "emissions monitoring"),
        _spec("noise_pollution", "Noise Pollution", "noise map", "acoustic monitoring urban"),
        _spec("light_pollution", "Light Pollution", "sky glow", "lighting ordinance"),
        _spec("soil_remediation", "Soil Remediation", "contaminated soil", "bioremediation"),
        _spec("groundwater_remediation", "Groundwater Remediation", "pump treat", "plume"),
        _spec("hazardous_waste", "Hazardous Waste", "hazmat", "toxic waste disposal"),
        _spec("nuclear_decommissioning", "Nuclear Decommissioning", "reactor decommission", "radwaste"),
        _spec("space_debris", "Space Debris", "orbital debris", "collision avoidance space"),
        _spec("satellite_communication", "Satellite Communication", "satcom", "ground station"),
        _spec("optical_communication", "Optical Communication", "fiber network", "wdm"),
        _spec("5g_core", "5G Core Network", "5g core", "network function virtualization"),
        _spec("iot_platforms", "IoT Platforms", "iot device", "mqtt", "edge iot"),
        _spec("digital_health", "Digital Health", "health app", "remote patient monitoring"),
        _spec("genetic_counseling", "Genetic Counseling", "genetic risk", "counseling genomics"),
        _spec("population_genomics", "Population Genomics", "gwas", "ancestry"),
        _spec("proteomics", "Proteomics", "mass spec proteomics", "protein network"),
        _spec("metabolomics", "Metabolomics", "metabolite", "lc ms metabolomics"),
        _spec("glycomics", "Glycomics", "glycan", "carbohydrate analysis"),
        _spec("lipidomics", "Lipidomics", "lipid profiling", "fatty acid"),
        _spec("structural_biology", "Structural Biology", "cryo em", "xray crystallography"),
        _spec("synthetic_biology", "Synthetic Biology", "gene circuit", "bio brick"),
        _spec("systems_biology", "Systems Biology", "pathway model", "omics integration"),
        _spec("developmental_biology", "Developmental Biology", "embryo", "morphogenesis"),
        _spec("marine_biology", "Marine Biology", "marine ecosystem", "fish biology"),
        _spec("freshwater_biology", "Freshwater Biology", "lake ecology", "river biology"),
        _spec("conservation_genetics", "Conservation Genetics", "genetic diversity", "conservation genomics"),
    ),
]


def _aliases_from_spec(key: str, title: str, keywords: Sequence[str]) -> Tuple[str, ...]:
    parts = [
        title,
        f"{title} systems",
        f"{title} intelligence",
        f"{title} analytics",
        key.replace("_", " "),
        *keywords,
    ]
    out: List[str] = []
    seen = set()
    for p in parts:
        n = " ".join(str(p).lower().split())
        if n and n not in seen:
            seen.add(n)
            out.append(n)
    return tuple(out)


def build_global_groups() -> Dict[str, Tuple[str, ...]]:
    groups: Dict[str, Tuple[str, ...]] = {}
    for key, title, keywords in GLOBAL_DOMAIN_SPECS:
        if key in groups:
            raise ValueError(f"duplicate family key: {key}")
        groups[key] = _aliases_from_spec(key, title, keywords)
    return groups


def _load_extended_from_json() -> Dict[str, Tuple[str, ...]]:
    path = Path(__file__).resolve().parents[1] / "config" / "specific_domain_names.json"
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    base_keys = set()
    try:
        from config.orion_x_domain_registry import _BASE_DOMAIN_ALIAS_GROUPS as core

        base_keys = set(core.keys())
    except Exception:
        pass
    out: Dict[str, Tuple[str, ...]] = {}
    for fam, block in (data.get("families") or {}).items():
        if fam in base_keys:
            continue
        names = list(block.get("base_specific_names") or [])
        if names:
            out[fam] = tuple(dict.fromkeys(str(n).lower().strip() for n in names if n))
    return out


def write_module(path: Path, groups: Dict[str, Tuple[str, ...]]) -> None:
    lines = [
        '"""Auto-generated global canonical domain families (world-scale taxonomy)."""',
        "",
        "from __future__ import annotations",
        "",
        "from typing import Dict, Tuple",
        "",
        "GLOBAL_DOMAIN_ALIAS_GROUPS: Dict[str, Tuple[str, ...]] = {",
    ]
    for key in sorted(groups):
        aliases = groups[key]
        lines.append(f'    "{key}": (')
        for alias in aliases:
            lines.append(f'        "{alias.replace(chr(34), "")}",')
        lines.append("    ),")
    lines.append("}")
    lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def _merge_expansion_catalog(groups: Dict[str, Tuple[str, ...]]) -> int:
    import sys

    scripts_dir = Path(__file__).resolve().parent
    if str(scripts_dir) not in sys.path:
        sys.path.insert(0, str(scripts_dir))
    from taxonomy_expansion_catalog import expansion_family_specs

    added = 0
    for key, title, keywords in expansion_family_specs():
        if key in groups:
            continue
        groups[key] = _aliases_from_spec(key, title, keywords)
        added += 1
    return added


def main() -> None:
    groups = build_global_groups()
    extra = _load_extended_from_json()
    for k, v in extra.items():
        if k not in groups:
            groups[k] = v
    expansion_added = _merge_expansion_catalog(groups)
    out = Path(__file__).resolve().parents[1] / "config" / "orion_x_global_domain_taxonomy.py"
    write_module(out, groups)
    print(f"Wrote {len(groups)} global families to {out} (+{expansion_added} expansion)")


if __name__ == "__main__":
    main()
