"""
ORION X — shared domain taxonomy and ontology-lock registry.

Purpose:
- one source of truth for world-scale domain alias matching (1000+ canonical families, 35000+ surfaces)
- map concrete mission phrases to canonical locked families
- provide shared lock defaults used by methodology, benchmark, and execution engines
"""

from __future__ import annotations

import re
from difflib import SequenceMatcher
from typing import Any, Dict, List, Optional, Set, Tuple

UNRESOLVED_DOMAIN = "unresolved_domain"

# Tokens that must not drive family routing on their own (prevents "and reasoning" collapse).
_ROUTING_STOP_TOKENS: Set[str] = {
    "a",
    "an",
    "and",
    "or",
    "the",
    "with",
    "for",
    "to",
    "of",
    "in",
    "on",
    "at",
    "by",
    "from",
    "into",
    "via",
    "as",
    "is",
    "are",
    "was",
    "were",
    "be",
    "been",
    "being",
    "this",
    "that",
    "these",
    "those",
    "it",
    "its",
    "their",
    "our",
    "your",
    "analysis",
    "analytics",
    "intelligence",
    "systems",
    "system",
    "modeling",
    "model",
    "prediction",
    "monitoring",
    "optimization",
    "control",
    "management",
    "planning",
    "assessment",
    "forecasting",
    "reasoning",
    "synchronization",
    "calibration",
    "diagnostics",
}


def _meaningful_alias_tokens(alias: str) -> Set[str]:
    return {token for token in _raw_keyword_tokens(alias) if token not in _ROUTING_STOP_TOKENS}


def _alias_is_degenerate(alias: str) -> bool:
    tokens = _meaningful_alias_tokens(alias)
    return not tokens

# Hard anti-collapse guard: these families can only win routing when the topic
# explicitly carries anchor vocabulary for that family.
_FAMILY_ANCHOR_TOKENS: Dict[str, Tuple[str, ...]] = {
    "retail_business": (
        "retail",
        "commerce",
        "warehouse",
        "inventory",
        "supply chain",
        "logistics",
        "customer",
        "procurement",
        "fulfillment",
    ),
    "medical_imaging": (
        "mammography",
        "breast imaging",
        "ultrasound",
        "radiology",
        "lesion",
        "tumor",
        "ct",
        "mri",
        "histopathology",
    ),
    "prosthetics_orthotics": (
        "prosthetic",
        "prosthetics",
        "orthotic",
        "orthotics",
        "amputee",
        "socket fit",
        "gait",
        "exoskeleton",
    ),
    "dermatology": (
        "dermatology",
        "dermatologic",
        "skin lesion",
        "melanoma",
        "dermoscopy",
        "eczema",
        "psoriasis",
    ),
    "forecasting": (
        "forecast",
        "time series",
        "horizon",
        "temporal",
        "seasonality",
        "rolling origin",
    ),
    "legal_governance": (
        "legal",
        "judicial",
        "court",
        "contract",
        "statutory",
        "compliance",
        "regulatory",
        "law enforcement",
    ),
    "networking": (
        "network",
        "networking",
        "wireless",
        "telecom",
        "spectrum",
        "5g",
        "6g",
        "sdn",
        "qos",
    ),
    "computer_vision": (
        "computer vision",
        "object detection",
        "segmentation",
        "visual inspection",
        "multi-camera",
        "bounding box",
        "opencv",
        "yolo",
        "camera feed",
        "video analytics",
    ),
    "biodiversity_monitoring": (
        "biodiversity",
        "species",
        "ecology",
        "wildlife",
        "habitat",
        "conservation",
    ),
    "construction_infrastructure": (
        "construction",
        "building information",
        "structural health",
        "civil engineering",
        "bim",
        "smart city infrastructure",
        "digital twin infrastructure",
        "infrastructure lifecycle",
    ),
    "traffic_safety": (
        "road accident",
        "traffic accident",
        "crash severity",
        "accident severity",
        "collision injury",
        "road safety",
        "traffic safety",
        "injury severity",
    ),
    "retail_business": (
        "retail",
        "shelf",
        "store",
        "commerce",
        "sku",
        "planogram",
        "checkout",
        "customer",
    ),
}


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip().lower())


_BASE_DOMAIN_ALIAS_GROUPS: Dict[str, Tuple[str, ...]] = {
    "aviation_intelligence": (
        "aviation intelligence systems",
        "air traffic management ai",
        "real-time flight congestion prediction",
        "weather-aware airspace coordination systems",
        "aircraft routing intelligence",
        "ads-b trajectory intelligence",
        "runway occupancy prediction",
        "atc decision support",
        "airspace congestion analytics",
        "flight trajectory optimization",
        "aviation",
        "air traffic",
        "airspace",
        "runway",
        "ads-b",
        "atc",
        "flight path",
        "trajectory",
    ),
    "medical_imaging": (
        "medical image segmentation",
        "medical detection systems",
        "histopathology ai",
        "radiology ai",
        "mri analysis",
        "ct scan intelligence",
        "ultrasound imaging",
        "x-ray interpretation",
        "retinal imaging",
        "surgical vision systems",
        "medical video analysis",
        "digital pathology",
        "cancer detection ai",
        "radiogenomics",
        "biomedical imaging fusion",
        "precision oncology",
        "clinical decision support",
        "lesion",
        "radiology",
        "histopathology",
        "medical imaging",
        "mri",
        "ct scan",
        "ultrasound",
        "x-ray",
        "segmentation",
    ),
    "computer_vision": (
        "autonomous driving vision",
        "agricultural vision",
        "drone vision systems",
        "satellite vision systems",
        "thermal vision ai",
        "gesture recognition",
        "human pose estimation",
        "scene understanding",
        "video analytics",
        "object tracking",
        "instance segmentation",
        "semantic segmentation",
        "image restoration",
        "image compression",
        "ocr systems",
        "remote sensing",
        "urban surveillance ai",
        "wildlife vision monitoring",
        "smart retail vision",
        "robotics vision",
        "sports vision analytics",
        "vision transformers",
        "industrial safety vision",
        "object detection",
        "computer vision",
        "image",
        "video",
        "vision transformer",
        "visual recognition",
    ),
    "face_recognition": (
        "facial recognition",
        "face recognition",
        "face verification",
        "face identification",
        "frvt",
        "arcface",
        "cosface",
        "identity intelligence",
    ),
    "biometric_attendance": (
        "biometric attendance",
        "time attendance",
        "employee check-in",
        "workforce recognition",
        "access control attendance",
    ),
    "biometric_spoofing": (
        "anti-spoof",
        "antispoof",
        "liveness",
        "presentation attack",
        "pad detection",
        "face spoof",
    ),
    "quantum_ml": (
        "quantum machine learning",
        "quantum optimization",
        "quantum chemistry",
        "quantum finance",
        "quantum simulation",
        "quantum error correction",
        "quantum hardware scheduling",
        "quantum cryptography",
        "variational quantum circuits",
        "quantum kernel learning",
        "hybrid quantum-classical ai",
        "nisq systems",
        "quantum resource optimization",
        "quantum sensor networks",
        "quantum communication",
        "quantum control systems",
        "quantum state estimation",
        "quantum reinforcement learning",
        "quantum computer vision",
        "quantum nlp",
        "variational quantum",
        "quantum kernel",
        "qubit",
        "entanglement",
        "nisq",
        "quantum circuit",
        "quantum classifier",
    ),
    "swarm_robotics": (
        "swarm robotics",
        "multi-agent coordination",
        "uav coordination",
        "drone swarm intelligence",
        "cooperative robotics",
        "distributed robotics",
        "uav swarm",
        "drone fleet",
        "multi-agent",
        "multi robot",
        "swarm",
    ),
    "robotics": (
        "autonomous navigation",
        "slam systems",
        "human-robot interaction",
        "surgical robotics",
        "industrial robotics",
        "rescue robotics",
        "warehouse robotics",
        "space robotics",
        "underwater robotics",
        "robotic grasping",
        "adaptive robotics",
        "reinforcement robotics",
        "edge robotics",
        "robotic perception",
        "autonomous vehicles",
        "robotic simulation",
        "intelligent mobility systems",
        "autonomous maritime systems",
        "agricultural robotics",
        "humanoid robotics",
        "exoskeleton systems",
        "intelligent prosthetics",
        "disaster response robotics",
        "cognitive robotics",
        "robotics",
        "robot navigation",
        "robot control",
        "manipulation",
        "autonomous robot",
    ),
    "bioinformatics": (
        "precision medicine",
        "drug discovery ai",
        "protein folding",
        "genomic diagnostics",
        "computational biology",
        "genomics ai",
        "proteomics",
        "metabolomics",
        "gene expression analysis",
        "crispr informatics",
        "systems biology",
        "synthetic biology",
        "dna sequence analysis",
        "protein interaction prediction",
        "pathway modeling",
        "cellular simulation",
        "biological network analysis",
        "biomedical knowledge graphs",
        "epigenetics modeling",
        "precision genomics",
        "rna intelligence systems",
        "single-cell analysis",
        "molecular interaction modeling",
        "genomics",
        "protein",
        "rna",
        "bioinformatics",
        "molecular",
        "sequence",
    ),
    "neuroscience": (
        "eeg analysis",
        "ecg analysis",
        "brain-computer interfaces",
        "neuroinformatics",
        "biomedical signal processing",
        "brain simulation",
        "neural dynamics modeling",
        "computational neuroscience",
        "neuroadaptive interfaces",
        "synaptic simulation",
        "neural circuit analysis",
        "cognitive digital twins",
        "memory modeling systems",
        "neuromorphic computing",
        "brain connectivity analysis",
        "ai consciousness research",
        "adaptive cognitive systems",
        "human-ai interaction modeling",
        "neural representation learning",
        "neuroprosthetic systems",
        "emotion-aware ai",
        "neuroscience",
        "brain",
        "eeg",
        "fmri",
        "spike train",
        "neural decoding",
    ),
    "cybersecurity": (
        "intrusion detection",
        "malware analysis",
        "threat intelligence",
        "adversarial ai",
        "network security analytics",
        "authentication systems",
        "secure federated learning",
        "vulnerability detection",
        "digital forensics",
        "blockchain security",
        "zero-trust systems",
        "ai-powered soc systems",
        "threat hunting",
        "secure edge ai",
        "privacy-preserving ai",
        "ai governance security",
        "identity intelligence",
        "insider threat analytics",
        "secure multi-agent systems",
        "cyber threat forecasting",
        "cybersecurity",
        "intrusion",
        "malware",
        "attack graph",
        "threat",
        "zero-trust",
        "network security",
        "ids",
    ),
    "financial_fraud": (
        "fraud detection",
        "credit risk modeling",
        "banking intelligence",
        "insurance analytics",
        "financial anomaly detection",
        "financial knowledge systems",
        "fraud graph analytics",
        "fraud",
        "aml",
        "transaction",
        "credit card",
        "banking",
        "financial",
    ),
    "graph_financial_risk": (
        "financial graph ai",
        "risk propagation modeling",
        "market volatility modeling",
        "systemic risk",
        "inter-bank",
        "contagion",
        "financial graph",
        "credit graph",
    ),
    "federated_ml": (
        "federated learning systems",
        "distributed ai optimization",
        "edge federated intelligence",
        "federated healthcare representation learning",
        "federated learning",
        "privacy-preserving",
        "secure aggregation",
        "client drift",
        "federated",
    ),
    "industrial_phm": (
        "industrial defect detection",
        "surface anomaly detection",
        "manufacturing inspection ai",
        "predictive maintenance",
        "smart manufacturing",
        "industrial iot",
        "factory automation",
        "digital twin systems",
        "sensor fusion systems",
        "industrial safety systems",
        "scada intelligence",
        "manufacturing forecasting",
        "autonomous industrial inspection",
        "industrial cyber-physical systems",
        "smart logistics",
        "food quality inspection",
        "industrial audio monitoring",
        "ppe compliance",
        "worker safety",
        "hazard monitoring",
        "factory safety",
        "industrial behavior risk",
        "quality inspection",
        "defect",
        "manufacturing",
        "phm",
        "industrial",
        "surface anomaly",
    ),
    "edge_ai": (
        "tinyml systems",
        "embedded ai",
        "fpga ai acceleration",
        "edge deployment systems",
        "real-time monitoring",
        "edge vision systems",
        "energy-aware edge ai",
        "real-time embedded analytics",
        "resource-constrained ai",
        "real-time ai scheduling",
        "ai infrastructure optimization",
        "ai observability systems",
        "ai reliability engineering",
        "ai scalability analytics",
        "high-assurance ai",
        "edge ai",
        "on-device",
        "quantization",
        "latency",
        "embedded inference",
        "mobile inference",
    ),
    "networking": (
        "wireless networking",
        "5g intelligence",
        "6g intelligence",
        "sdn systems",
        "qos optimization",
        "mesh networking",
        "vehicular networks",
        "edge-cloud coordination",
        "distributed systems",
        "federated networking",
        "routing optimization",
        "network traffic prediction",
        "communication-efficient ai",
        "satellite communications",
        "intelligent routing systems",
        "smart spectrum management",
        "cognitive radio networks",
        "network intrusion analytics",
        "iot communication systems",
        "real-time distributed inference",
        "networking",
        "network traffic",
        "routing protocol",
        "congestion control",
        "wireless",
    ),
    "scientific_computing": (
        "computational fluid dynamics",
        "molecular dynamics",
        "scientific simulation",
        "numerical optimization",
        "hpc optimization",
        "engineering simulation",
        "atomistic modeling",
        "energy grid simulation",
        "scientific optimization",
        "digital physics",
        "structural mechanics simulation",
        "scientific visualization",
        "scientific workflow automation",
        "ai-augmented scientific computing",
        "multi-scale simulation intelligence",
        "scientific meta-learning",
        "computational physics",
        "scientific computing",
        "numerical solver",
        "pde",
        "simulation",
        "finite element",
    ),
    "physics": (
        "plasma simulation",
        "multi-physics ai systems",
        "interdisciplinary research systems",
        "universal modeling architectures",
        "physics",
        "physical system",
        "thermodynamics",
        "particle",
        "quantum simulation",
    ),
    "chemistry": (
        "computational chemistry",
        "chemical reaction simulation",
        "catalysis optimization",
        "surface chemistry ai",
        "electrochemical systems",
        "quantum chemistry systems",
        "chemical process optimization",
        "thermochemical modeling",
        "molecular property prediction",
        "chemistry",
        "chemical",
        "molecule",
        "reaction prediction",
        "molecular property",
    ),
    "materials_science": (
        "materials informatics",
        "crystal structure prediction",
        "polymer modeling",
        "nanomaterials intelligence",
        "battery materials modeling",
        "semiconductor simulation",
        "alloy optimization",
        "smart materials intelligence",
        "photonic materials simulation",
        "materials discovery ai",
        "materials science",
        "materials",
        "alloy",
        "crystal",
        "microstructure",
        "materials discovery",
    ),
    "astronomy": (
        "astrophysical signal analysis",
        "exoplanet detection",
        "telescope calibration",
        "orbital dynamics",
        "space weather forecasting",
        "deep space ai",
        "satellite intelligence",
        "cosmic event prediction",
        "spacecraft navigation",
        "radio astronomy",
        "gravitational wave detection",
        "planetary imaging",
        "astrobiology simulation",
        "space mission planning",
        "interstellar signal intelligence",
        "autonomous space systems",
        "space robotics",
        "orbital collision prediction",
        "astrophysical simulations",
        "space traffic intelligence",
        "astronomy",
        "astronomical",
        "telescope",
        "galaxy",
        "cosmic",
        "exoplanet",
    ),
    "audio_sensing": (
        "acoustic event detection",
        "speech enhancement",
        "audio source separation",
        "music intelligence",
        "environmental sound analysis",
        "radar signal processing",
        "sonar intelligence",
        "seismic signal analysis",
        "audio-visual fusion",
        "emotion recognition",
        "voice biometrics",
        "audio forensics",
        "hearing assistance ai",
        "real-time audio intelligence",
        "multichannel signal processing",
        "rf signal intelligence",
        "underwater acoustic ai",
        "wireless signal intelligence",
        "audio",
        "acoustic",
        "speech",
        "sound event",
        "urban sound",
    ),
    "multimodal_ai": (
        "multimodal vision systems",
        "vision-language models",
        "foundation models",
        "multimodal agents",
        "embodied ai",
        "world models",
        "generalist ai systems",
        "video-language intelligence",
        "interactive ai systems",
        "ai planning architectures",
        "multimodal reasoning",
        "ai memory systems",
        "autonomous ai research agents",
        "cross-modal retrieval",
        "unified ai systems",
        "cognitive architectures",
        "multimodal scientific ai",
        "embodied simulation systems",
        "general intelligence research",
        "tool-augmented ai",
        "ai coordination systems",
        "cross-domain scientific intelligence",
        "generalized research orchestration",
        "universal ontology-native scientific intelligence",
        "autonomous research systems",
        "self-evolving ai",
        "universal scientific intelligence",
        "synthetic intelligence",
        "ai for scientific discovery",
        "human digital twins",
        "autonomous scientific agents",
        "adaptive foundation models",
        "universal simulation systems",
        "ai-driven scientific hypothesis generation",
        "hybrid biological-ai systems",
        "machine creativity systems",
        "artificial cognitive ecosystems",
        "multimodal",
        "vision-language",
        "audio-visual",
        "cross-modal",
        "sensor fusion",
    ),
    "climate_systems": (
        "climate simulation",
        "climate intelligence",
        "carbon modeling",
        "environmental monitoring",
        "air pollution intelligence",
        "water resource forecasting",
        "sustainable infrastructure ai",
        "disaster prediction systems",
        "climate risk modeling",
        "ecological forecasting",
        "green computing systems",
        "hydrological modeling",
        "oceanographic forecasting",
        "environmental sensor networks",
        "waste management",
        "recycling",
        "waste segregation",
        "smart waste",
        "environmental classification",
        "climate systems",
        "climate",
        "weather",
        "earth system",
        "streamflow",
        "hydrology",
        "atmospheric",
        "pm2.5",
        "air quality",
    ),
    "agriculture_food": (
        "precision agriculture",
        "crop yield prediction",
        "crop disease detection",
        "smart irrigation systems",
        "agricultural robotics",
        "soil health intelligence",
        "livestock monitoring",
        "smart greenhouse systems",
        "agricultural drone analytics",
        "climate-aware farming",
        "agricultural supply chain optimization",
        "food quality inspection",
        "pest detection systems",
        "plant phenotyping",
        "agri-iot systems",
        "sustainable farming intelligence",
        "smart aquaculture",
        "agricultural forecasting",
        "food distribution analytics",
        "agricultural risk modeling",
        "smart fertilizer optimization",
        "seed quality intelligence",
        "autonomous harvesting systems",
        "agricultural sensor networks",
        "vertical farming ai",
        "hydroponic intelligence systems",
        "farm digital twins",
        "smart dairy analytics",
        "crop nutrient monitoring",
        "agricultural market intelligence",
    ),
    "legal_governance": (
        "legal document intelligence",
        "ai contract analysis",
        "regulatory compliance systems",
        "judicial analytics",
        "legal knowledge graphs",
        "constitutional analysis ai",
        "ai for law enforcement",
        "court case prediction",
        "ai ethics governance",
        "digital rights intelligence",
        "tax intelligence systems",
        "regulatory risk modeling",
        "legal nlp",
        "contract analysis",
        "judicial",
        "regulatory compliance",
        "legal knowledge graph",
    ),
    "government_policy": (
        "policy forecasting systems",
        "government decision intelligence",
        "public governance systems",
        "public sector analytics",
        "e-governance systems",
        "civic intelligence platforms",
        "legislative intelligence",
        "ai policy simulation",
        "government",
        "public governance",
        "legislative",
        "policy simulation",
        "public sector",
    ),
    "defense_systems": (
        "battlefield intelligence systems",
        "autonomous defense systems",
        "tactical decision intelligence",
        "military simulation systems",
        "cyber warfare analytics",
        "defense drone coordination",
        "strategic threat modeling",
        "autonomous surveillance systems",
        "multi-agent defense coordination",
        "defense logistics optimization",
        "naval intelligence systems",
        "missile guidance intelligence",
        "electronic warfare analytics",
        "secure tactical communication",
        "intelligence fusion systems",
        "threat propagation modeling",
        "real-time combat analytics",
        "battlefield sensor fusion",
        "defense infrastructure protection",
        "strategic resource intelligence",
        "battlefield",
        "defense",
        "military",
        "tactical",
        "combat analytics",
    ),
    "ocean_marine": (
        "oceanographic forecasting",
        "marine ecosystem intelligence",
        "underwater robotics",
        "sonar signal intelligence",
        "smart fisheries analytics",
        "coastal risk modeling",
        "marine traffic intelligence",
        "autonomous maritime navigation",
        "ocean pollution monitoring",
        "marine climate intelligence",
        "smart port systems",
        "underwater communication systems",
        "marine digital twins",
        "ocean resource forecasting",
        "deep sea exploration ai",
        "coral reef monitoring",
        "maritime threat analytics",
        "underwater sensor networks",
        "marine energy systems",
        "smart shipping optimization",
        "oceanographic",
        "marine",
        "maritime",
        "underwater",
        "sonar",
        "smart shipping",
    ),
    "geology_mining": (
        "mineral exploration ai",
        "geological risk forecasting",
        "seismic intelligence systems",
        "smart mining analytics",
        "earthquake prediction systems",
        "geospatial intelligence",
        "remote geological sensing",
        "oil & gas exploration ai",
        "terrain risk modeling",
        "mining safety systems",
        "resource extraction optimization",
        "earth observation intelligence",
        "geological simulation systems",
        "geothermal intelligence",
        "subsurface mapping systems",
        "smart excavation robotics",
        "mineral supply intelligence",
        "landslide prediction systems",
        "geo-spatial digital twins",
        "earth systems analytics",
        "geological",
        "mining",
        "seismic",
        "earthquake",
        "geospatial",
        "subsurface",
        "oil & gas",
    ),
    "traffic_safety": (
        "road accident severity prediction",
        "traffic accident severity analytics",
        "crash severity classification",
        "road traffic safety intelligence",
        "collision injury severity modeling",
        "accident severity forecasting",
        "traffic safety operations",
        "vehicle crash injury prediction",
        "traffic collision severity",
        "road crash analytics",
        "accident hotspot mapping",
        "black spot road safety",
        "vulnerable road user safety",
        "road accident",
        "traffic accident",
        "crash",
        "accident",
        "severity",
        "collision",
        "road safety",
        "traffic safety",
        "injury severity",
        "rta",
        "traffic crash",
    ),
    "construction_infrastructure": (
        "smart construction analytics",
        "infrastructure risk modeling",
        "building information intelligence",
        "structural health monitoring",
        "smart city systems",
        "urban infrastructure forecasting",
        "autonomous construction robotics",
        "construction safety intelligence",
        "civil engineering simulation",
        "smart traffic infrastructure",
        "digital twin infrastructure",
        "sustainable building intelligence",
        "smart utility networks",
        "real-time infrastructure monitoring",
        "intelligent urban planning",
        "construction supply analytics",
        "smart road monitoring",
        "earthquake-resilient infrastructure",
        "autonomous inspection systems",
        "infrastructure lifecycle forecasting",
        "construction",
        "infrastructure",
        "structural health",
        "building information",
        "urban planning",
        "smart utility",
    ),
    "retail_business": (
        "retail recommendation systems",
        "customer behavior intelligence",
        "smart inventory forecasting",
        "consumer analytics",
        "supply chain disruption prediction",
        "supply chain disruption",
        "supply chain intelligence",
        "supply chain optimization",
        "logistics optimization",
        "logistics optimization system",
        "logistics intelligence",
        "warehouse and logistics optimization",
        "retail supply optimization",
        "smart pricing systems",
        "demand forecasting intelligence",
        "customer segmentation ai",
        "omnichannel retail analytics",
        "retail fraud detection",
        "personalized commerce systems",
        "shopping pattern analytics",
        "retail digital twins",
        "smart warehouse forecasting",
        "ai marketing intelligence",
        "customer lifetime modeling",
        "retail logistics optimization",
        "smart checkout systems",
        "e-commerce intelligence",
        "business risk forecasting",
        "retail",
        "commerce",
        "customer behavior",
        "smart pricing",
        "demand forecasting",
    ),
    "media_creative": (
        "media recommendation systems",
        "ai video generation",
        "ai music intelligence",
        "content moderation systems",
        "deepfake detection",
        "creative ai systems",
        "gaming intelligence",
        "interactive storytelling ai",
        "sports broadcast analytics",
        "virtual production systems",
        "ai animation systems",
        "audience behavior intelligence",
        "social media analytics",
        "real-time streaming intelligence",
        "content personalization",
        "ai journalism systems",
        "digital media forecasting",
        "immersive ar/vr systems",
        "entertainment recommendation ai",
        "multimodal creative intelligence",
        "media recommendation",
        "video generation",
        "deepfake detection",
        "content moderation",
        "streaming intelligence",
    ),
    "sports_human_performance": (
        "sports performance analytics",
        "athlete monitoring systems",
        "injury prediction intelligence",
        "smart fitness systems",
        "human motion analytics",
        "ai coaching systems",
        "biomechanics intelligence",
        "real-time sports vision",
        "team strategy analytics",
        "wearable health intelligence",
        "smart rehabilitation systems",
        "performance forecasting systems",
        "esports intelligence",
        "human fatigue modeling",
        "ai nutrition systems",
        "cognitive sports analytics",
        "human recovery forecasting",
        "ai sports commentary",
        "tactical sports intelligence",
        "smart stadium systems",
        "sports",
        "athlete",
        "biomechanics",
        "rehabilitation",
        "fitness systems",
    ),
    "telecom_systems": (
        "federated telecom resource optimization",
        "telecom traffic forecasting",
        "intelligent spectrum allocation",
        "6g autonomous networking",
        "telecom fraud detection",
        "smart base station optimization",
        "edge telecom intelligence",
        "real-time telecom analytics",
        "telecom qos optimization",
        "satellite telecom systems",
        "communication resource forecasting",
        "telecom cybersecurity",
        "autonomous telecom orchestration",
        "smart signal routing",
        "telecom infrastructure forecasting",
        "ai for network congestion control",
        "intelligent handoff optimization",
        "telecom failure prediction",
        "multi-access edge computing",
        "telecom resource scheduling",
        "autonomous communication intelligence",
        "telecom resource optimization",
        "telecom",
        "base station",
        "handoff optimization",
        "spectrum allocation",
        "multi-access edge computing",
    ),
    "human_systems": (
        "human-centered cognitive workload intelligence",
        "cognitive workload intelligence",
        "human digital behavior modeling",
        "ai-augmented collaboration systems",
        "workplace intelligence",
        "human trust modeling",
        "social risk forecasting",
        "human-ai coordination",
        "workforce automation analytics",
        "human attention modeling",
        "behavioral economics intelligence",
        "ai-augmented decision systems",
        "human cognitive load prediction",
        "smart accessibility systems",
        "human emotion intelligence",
        "human safety analytics",
        "ai inclusivity systems",
        "human-centered robotics",
        "ai mental wellness systems",
        "adaptive human interfaces",
        "human performance forecasting",
        "ai social simulation systems",
        "human trust",
        "cognitive load",
        "workplace intelligence",
        "accessibility systems",
        "mental wellness",
    ),
    "energy_systems": (
        "smart grid ai",
        "renewable energy forecasting",
        "energy optimization",
        "renewable resource intelligence",
        "energy market analytics",
        "marine energy systems",
        "smart utility networks",
        "energy systems",
        "smart grid",
        "renewable energy",
        "energy market",
        "utility networks",
    ),
    "reinforcement_learning": (
        "quantum reinforcement learning",
        "reinforcement robotics",
        "algorithmic trading",
        "policy gradient",
        "ppo",
        "mujoco",
        "atari",
        "mdp",
        "reinforcement learning",
    ),
    "retrieval": (
        "retrieval-augmented generation",
        "question answering",
        "semantic retrieval",
        "document intelligence",
        "knowledge graph nlp",
        "text-to-sql systems",
        "semantic retrieval",
        "cross-modal retrieval",
        "retrieval",
        "semantic search",
        "bm25",
        "rerank",
        "dense retrieval",
        "mrr",
        "ndcg",
        "beir",
    ),
    "forecasting": (
        "healthcare forecasting",
        "disease prediction",
        "pandemic modeling",
        "financial forecasting",
        "economic forecasting",
        "manufacturing forecasting",
        "space weather forecasting",
        "mobility forecasting",
        "social forecasting",
        "agricultural forecasting",
        "yield prediction systems",
        "brain signal forecasting",
        "forecast",
        "time series",
        "rolling-origin",
        "horizon",
        "forecasting",
    ),
    "nlp": (
        "large language models",
        "conversational ai",
        "machine translation",
        "summarization systems",
        "biomedical nlp",
        "legal nlp",
        "scientific nlp",
        "code generation",
        "program synthesis",
        "semantic parsing",
        "speech recognition",
        "speech synthesis",
        "multilingual nlp",
        "low-resource nlp",
        "ai reasoning systems",
        "agentic ai",
        "prompt optimization",
        "alignment systems",
        "dialogue systems",
        "language safety systems",
        "hallucination detection",
        "ai tutoring systems",
        "personalized learning ai",
        "educational knowledge graphs",
        "ai ethics systems",
        "public policy ai",
        "nlp",
        "language model",
        "llm",
        "translation",
        "summarization",
        "text classification",
        "question answering",
        "code generation",
    ),
}

from config.orion_x_global_domain_taxonomy import GLOBAL_DOMAIN_ALIAS_GROUPS as _GLOBAL_DOMAIN_ALIAS_GROUPS

for _gk, _gv in _GLOBAL_DOMAIN_ALIAS_GROUPS.items():
    if _gk not in _BASE_DOMAIN_ALIAS_GROUPS:
        _BASE_DOMAIN_ALIAS_GROUPS[_gk] = _gv

from config.orion_x_extended_domain_families import EXTENDED_DOMAIN_ALIAS_GROUPS as _EXTENDED_DOMAIN_ALIAS_GROUPS

for _ek, _ev in _EXTENDED_DOMAIN_ALIAS_GROUPS.items():
    _BASE_DOMAIN_ALIAS_GROUPS[_ek] = _ev

from config.orion_x_scaled_domain_families import merge_scaled_into_registry as _merge_scaled_domain_families

_SCALED_DOMAIN_COUNT = _merge_scaled_domain_families(_BASE_DOMAIN_ALIAS_GROUPS)

_TARGET_ROUTING_SURFACE_COUNT = 50000
_TARGET_DOMAIN_ALIAS_COUNT = 120

_DOMAIN_OPERATIONAL_PREFIXES: Tuple[str, ...] = (
    "real-time",
    "distributed",
    "edge",
    "multi-site",
    "uncertainty-aware",
    "large-scale",
    "field-deployed",
    "production-grade",
    "mission-critical",
    "cross-domain",
)

_DOMAIN_CONTEXT_SUFFIXES: Tuple[str, ...] = (
    "coordination",
    "synchronization",
    "deployment",
    "operations",
    "workflows",
    "infrastructure",
    "telemetry",
    "governance",
    "validation",
    "orchestration",
)

_DOMAIN_CONCEPT_HINTS: Dict[str, Tuple[str, ...]] = {
    "construction_infrastructure": (
        "tunnel stability",
        "underground tunnel",
        "geotechnical engineering",
        "geomechanics",
        "rock mechanics",
        "tunnel boring",
        "tunnel lining",
        "ground settlement",
        "subsurface deformation",
        "rock mass stability",
        "excavation safety",
        "shotcrete support",
    ),
    "geology_mining": (
        "underground mining",
        "ore body modeling",
        "stratigraphy",
        "borehole analysis",
        "drilling intelligence",
        "fault zone mapping",
        "ground control",
        "rockfall prediction",
        "mine ventilation",
        "subsurface stress",
    ),
    "legal_governance": (
        "judicial reasoning",
        "precedent analysis",
        "case law retrieval",
        "statutory interpretation",
        "jurisprudence",
        "constitutional reasoning",
        "litigation analytics",
        "tribunal intelligence",
        "legal citation graph",
        "contract intelligence",
    ),
    "agriculture_food": (
        "crop intelligence",
        "soil nutrient modeling",
        "irrigation control",
        "pest propagation",
        "yield estimation",
        "farm sensor fusion",
        "canopy monitoring",
        "harvest planning",
        "plant disease surveillance",
        "field robotics",
    ),
    "ocean_marine": (
        "ocean current dynamics",
        "salinity modeling",
        "bathymetry analytics",
        "vessel trajectory intelligence",
        "buoy assimilation",
        "maritime communications",
        "wave forecasting",
        "underwater acoustics",
        "port logistics",
        "marine routing",
    ),
    "medical_imaging": (
        "radiomics",
        "clinical imaging",
        "diagnostic triage",
        "tumor detection",
        "lesion analysis",
        "pathology imaging",
        "imaging biomarker",
        "patient scan review",
    ),
    "telecom_systems": (
        "ran optimization",
        "core network control",
        "network slicing",
        "fronthaul analytics",
        "backhaul optimization",
        "qos assurance",
        "qoe modeling",
        "handover prediction",
        "spectrum efficiency",
        "baseband scheduling",
    ),
    "retail_business": (
        "inventory intelligence",
        "warehouse congestion",
        "supplier dependency",
        "procurement analytics",
        "fulfillment planning",
        "replenishment optimization",
        "merchandising intelligence",
        "last-mile logistics",
        "demand sensing",
        "retail operations",
    ),
    "cybersecurity": (
        "attack path reasoning",
        "threat hunting",
        "malware intelligence",
        "phishing detection",
        "security operations center",
        "zero trust",
        "siem analytics",
        "insider threat",
        "exploit prediction",
        "adversary modeling",
    ),
    "energy_systems": (
        "grid dispatch",
        "load balancing",
        "voltage stability",
        "frequency control",
        "battery scheduling",
        "microgrid optimization",
        "renewable dispatch",
        "distribution grid analytics",
        "generation planning",
        "power systems",
    ),
}

_DOMAIN_NOISE_TOKENS = {
    "ai",
    "based",
    "system",
    "systems",
    "intelligence",
    "analytics",
    "intelligent",
    "smart",
    "autonomous",
    "real",
    "time",
    "prediction",
    "predictive",
    "optimization",
    "modeling",
    "analysis",
    "simulation",
    "framework",
    "platform",
    "monitoring",
    "driven",
    "advanced",
    "adaptive",
}

_DOMAIN_SUFFIXES = (
    "modeling",
    "prediction",
    "monitoring",
    "analysis",
    "reasoning",
    "planning",
    "control",
    "optimization",
    "assessment",
    "simulation",
    "management",
    "forecasting",
    "detection",
    "classification",
    "routing",
    "calibration",
    "diagnostics",
    "fusion",
    "correlation",
    "prioritization",
)


def _stem_domain_token(token: str) -> str:
    tok = (token or "").lower().strip()
    for suffix in ("ization", "ational", "ation", "ment", "ments", "ingly", "ing", "edly", "ed", "ies", "es", "s"):
        if len(tok) > len(suffix) + 3 and tok.endswith(suffix):
            if suffix == "ies":
                return tok[:-3] + "y"
            return tok[: -len(suffix)]
    return tok


def _keyword_tokens(text: str) -> List[str]:
    tokens: List[str] = []
    seen: Set[str] = set()
    for raw in re.findall(r"[a-z0-9]+", _norm(text)):
        token = _stem_domain_token(raw)
        if len(token) < 3 or token in _DOMAIN_NOISE_TOKENS:
            continue
        if token not in seen:
            seen.add(token)
            tokens.append(token)
    return tokens


def _raw_keyword_tokens(text: str) -> List[str]:
    tokens: List[str] = []
    seen: Set[str] = set()
    for raw in re.findall(r"[a-z0-9]+", _norm(text)):
        if len(raw) < 3 or raw in _DOMAIN_NOISE_TOKENS:
            continue
        if raw not in seen:
            seen.add(raw)
            tokens.append(raw)
    return tokens


def _token_bigrams(tokens: List[str]) -> Set[str]:
    return {f"{left} {right}" for left, right in zip(tokens, tokens[1:]) if left and right}


def _expand_domain_aliases(family: str, aliases: Tuple[str, ...]) -> Tuple[str, ...]:
    ordered: List[str] = []
    seen: Set[str] = set()

    def add(text: str) -> None:
        normed = _norm(text)
        if not normed or normed in seen:
            return
        seen.add(normed)
        ordered.append(normed)

    for alias in aliases:
        add(alias)
    for hint in _DOMAIN_CONCEPT_HINTS.get(family, ()):
        add(hint)

    raw_pool = list(dict.fromkeys(_raw_keyword_tokens(" ".join(aliases))))
    token_pool = _keyword_tokens(" ".join(ordered))
    family_tokens = _keyword_tokens(family.replace("_", " "))

    for token in token_pool:
        add(token)
    for token in token_pool:
        for suffix in _DOMAIN_SUFFIXES:
            add(f"{token} {suffix}")
        add(f"{token} systems")
        add(f"{token} intelligence")
        for ctx in _DOMAIN_CONTEXT_SUFFIXES:
            add(f"{token} {ctx}")

    for left_idx, left in enumerate(token_pool):
        for right in token_pool[left_idx + 1 : left_idx + 12]:
            add(f"{left} {right}")
            add(f"{left} {right} systems")

    for family_token in family_tokens:
        for token in token_pool[:20]:
            add(f"{family_token} {token}")

    for left_idx, left in enumerate(raw_pool):
        for right in raw_pool[left_idx + 1 : left_idx + 4]:
            add(f"{left} {right}")

    for prefix in _DOMAIN_OPERATIONAL_PREFIXES:
        for token in token_pool[:18]:
            add(f"{prefix} {token}")

    cap = _TARGET_DOMAIN_ALIAS_COUNT
    return tuple(ordered[:cap] if len(ordered) > cap else ordered)


DOMAIN_ALIAS_GROUPS: Dict[str, Tuple[str, ...]] = {
    family: _expand_domain_aliases(family, aliases)
    for family, aliases in _BASE_DOMAIN_ALIAS_GROUPS.items()
}

_BASE_DOMAIN_SURFACES: Dict[str, Tuple[str, ...]] = {
    family: tuple(
        dict.fromkeys(
            [
                *list(_BASE_DOMAIN_ALIAS_GROUPS.get(family) or ()),
                *list(_DOMAIN_CONCEPT_HINTS.get(family) or ()),
                *list(DOMAIN_ALIAS_GROUPS.get(family) or ()),
                family.replace("_", " "),
            ]
        )
    )
    for family in DOMAIN_ALIAS_GROUPS
}

_EXACT_DOMAIN_LOOKUP: Dict[str, str] = {}
for _family, _aliases in DOMAIN_ALIAS_GROUPS.items():
    for _surface in (
        _family,
        _family.replace("_", " "),
        *list(_BASE_DOMAIN_ALIAS_GROUPS.get(_family) or ()),
        *list(_DOMAIN_CONCEPT_HINTS.get(_family) or ()),
        *_aliases,
    ):
        _normed_surface = _norm(str(_surface or ""))
        if _normed_surface and _normed_surface not in _EXACT_DOMAIN_LOOKUP:
            _EXACT_DOMAIN_LOOKUP[_normed_surface] = _family

_BASE_RAW_TOKEN_INDEX: Dict[str, Set[str]] = {
    family: set(_raw_keyword_tokens(" ".join(_BASE_DOMAIN_SURFACES.get(family) or ())))
    for family in DOMAIN_ALIAS_GROUPS
}

_BASE_STEM_TOKEN_INDEX: Dict[str, Set[str]] = {
    family: set(_keyword_tokens(" ".join(_BASE_DOMAIN_SURFACES.get(family) or ())))
    for family in DOMAIN_ALIAS_GROUPS
}

_BASE_RAW_BIGRAM_INDEX: Dict[str, Set[str]] = {
    family: _token_bigrams(_raw_keyword_tokens(" ".join(_BASE_DOMAIN_SURFACES.get(family) or ())))
    for family in DOMAIN_ALIAS_GROUPS
}

_FAMILY_SPECIFICITY_INDEX: Dict[str, float] = {
    family: (
        sum(len(_raw_keyword_tokens(surface)) for surface in list(_BASE_DOMAIN_SURFACES.get(family) or ())[:24])
        / max(len(list(_BASE_DOMAIN_SURFACES.get(family) or ())[:24]), 1)
    )
    for family in DOMAIN_ALIAS_GROUPS
}

_BASE_TOKEN_FAMILY_FREQUENCY: Dict[str, int] = {}
for _family, _tokens in _BASE_RAW_TOKEN_INDEX.items():
    for _token in _tokens:
        _BASE_TOKEN_FAMILY_FREQUENCY[_token] = _BASE_TOKEN_FAMILY_FREQUENCY.get(_token, 0) + 1

_DOMAIN_TOKEN_INDEX: Dict[str, Set[str]] = {
    family: set(_keyword_tokens(" ".join(aliases)))
    for family, aliases in DOMAIN_ALIAS_GROUPS.items()
}

_DOMAIN_BIGRAM_INDEX: Dict[str, Set[str]] = {
    family: _token_bigrams(list(_DOMAIN_TOKEN_INDEX.get(family) or []))
    for family in DOMAIN_ALIAS_GROUPS
}

_TOKEN_FAMILY_INDEX: Dict[str, Set[str]] = {}
for _family, _tokens in _DOMAIN_TOKEN_INDEX.items():
    for _token in _tokens:
        _TOKEN_FAMILY_INDEX.setdefault(_token, set()).add(_family)


def _candidate_families(blob: str, *, limit: int = 16) -> List[str]:
    ranked: Dict[str, float] = {}
    for token in _keyword_tokens(blob):
        for family in _TOKEN_FAMILY_INDEX.get(token) or ():
            ranked[family] = ranked.get(family, 0.0) + 1.0
    if not ranked:
        return list(DOMAIN_ALIAS_GROUPS.keys())
    ordered = [family for family, _ in sorted(ranked.items(), key=lambda item: (-item[1], item[0]))]
    return ordered[:limit]


def _alias_exact_hit(alias: str, blob: str, blob_raw_tokens: Set[str]) -> bool:
    if _alias_is_degenerate(alias):
        return False
    alias_tokens = _raw_keyword_tokens(alias)
    if not alias_tokens:
        return False
    if len(alias_tokens) == 1:
        token = alias_tokens[0]
        if token in _ROUTING_STOP_TOKENS or len(token) <= 2:
            return False
        return token in blob_raw_tokens
    meaningful = _meaningful_alias_tokens(alias)
    if not meaningful or not meaningful.issubset(blob_raw_tokens):
        return False
    return _norm(alias) in blob


def _alias_token_overlap(alias: str, blob_raw_tokens: Set[str]) -> int:
    alias_tokens = set(_raw_keyword_tokens(alias))
    if not alias_tokens:
        return 0
    return len(alias_tokens & blob_raw_tokens)


def _token_specificity(token: str) -> float:
    freq = max(1, int(_BASE_TOKEN_FAMILY_FREQUENCY.get(token) or 1))
    return 1.0 + (1.8 / (freq ** 0.5))


def _base_similarity_score(blob: str, family: str) -> float:
    surfaces = list(_BASE_DOMAIN_SURFACES.get(family) or ())
    best_surface_similarity = max((SequenceMatcher(None, blob, surface).ratio() for surface in surfaces[:40]), default=0.0)
    family_similarity = SequenceMatcher(None, blob, family.replace("_", " ")).ratio()
    return max(best_surface_similarity, family_similarity)


def _domain_similarity_score(blob: str, family: str) -> float:
    tokens = _keyword_tokens(blob)
    if not tokens:
        return 0.0
    token_set = set(tokens)
    bigrams = _token_bigrams(tokens)
    family_tokens = _DOMAIN_TOKEN_INDEX.get(family) or set()
    family_bigrams = _DOMAIN_BIGRAM_INDEX.get(family) or set()
    token_overlap = len(token_set & family_tokens)
    bigram_overlap = len(bigrams & family_bigrams)
    best_alias_similarity = max(
        (SequenceMatcher(None, blob, alias).ratio() for alias in list(DOMAIN_ALIAS_GROUPS.get(family) or ())[:60]),
        default=0.0,
    )
    family_similarity = SequenceMatcher(None, blob, family.replace("_", " ")).ratio()
    exact_hits = sum(1 for alias in DOMAIN_ALIAS_GROUPS.get(family) or () if alias and alias in blob)
    if token_overlap == 0 and bigram_overlap == 0 and max(best_alias_similarity, family_similarity) < 0.46:
        return 0.0
    return (
        exact_hits * 5.0
        + token_overlap * 1.4
        + bigram_overlap * 2.1
        + max(best_alias_similarity, family_similarity) * 3.0
    )


def _passes_family_anchor_gate(blob: str, family: str) -> bool:
    anchors = _FAMILY_ANCHOR_TOKENS.get(family)
    if not anchors:
        return True
    low = _norm(blob)
    return any(anchor in low for anchor in anchors)


def _passes_compound_family_anchor_gate(blob: str, family: str) -> bool:
    """Require industry prefix for compound families like gas_computer_vision."""
    fam = str(family or "").lower()
    low = _norm(blob)
    if fam.endswith("_computer_vision") and fam not in {"computer_vision", "computer_vision_research"}:
        prefix = fam[: -len("_computer_vision")].replace("_", " ")
        if prefix and prefix not in low and "computer vision" not in low:
            return False
    return _passes_family_anchor_gate(blob, family)


def _family_evidence_score(blob: str, family: str) -> Dict[str, Any]:
    raw_tokens = _raw_keyword_tokens(blob)
    raw_token_set = set(raw_tokens)
    stem_tokens = _keyword_tokens(blob)
    stem_token_set = set(stem_tokens)
    raw_bigrams = _token_bigrams(raw_tokens)
    surfaces = list(_BASE_DOMAIN_SURFACES.get(family) or ())
    exact_aliases = [alias for alias in surfaces if _alias_exact_hit(alias, blob, raw_token_set)]
    partial_aliases = []
    token_richness = 0.0
    for alias in surfaces:
        if _alias_is_degenerate(alias):
            continue
        overlap = _alias_token_overlap(alias, raw_token_set)
        if overlap <= 0:
            continue
        overlap_tokens = set(_raw_keyword_tokens(alias)) & raw_token_set
        if not overlap_tokens or all(token in _ROUTING_STOP_TOKENS for token in overlap_tokens):
            continue
        alias_token_count = len(_raw_keyword_tokens(alias))
        specificity_bonus = sum(_token_specificity(token) for token in overlap_tokens if token not in _ROUTING_STOP_TOKENS)
        if specificity_bonus <= 0:
            continue
        token_richness += specificity_bonus * (1.2 if alias_token_count > 1 else 0.65)
        partial_aliases.append((specificity_bonus, overlap, alias_token_count, len(_norm(alias)), alias))
    partial_aliases.sort(key=lambda item: (-item[0], -item[1], -item[2], -item[3], item[4]))
    matched_aliases = [alias for _, _, _, _, alias in partial_aliases[:6]]
    if not matched_aliases:
        matched_aliases = exact_aliases[:6]

    overlap_tokens = raw_token_set & (_BASE_RAW_TOKEN_INDEX.get(family) or set())
    raw_overlap = len(overlap_tokens)
    weighted_raw_overlap = sum(_token_specificity(token) for token in overlap_tokens)
    stem_overlap = len(stem_token_set & (_BASE_STEM_TOKEN_INDEX.get(family) or set()))
    raw_bigram_overlap = len(raw_bigrams & (_BASE_RAW_BIGRAM_INDEX.get(family) or set()))
    family_token_overlap = len(raw_token_set & set(_raw_keyword_tokens(family.replace("_", " "))))
    multiword_exact_hits = sum(1 for alias in exact_aliases if len(_raw_keyword_tokens(alias)) > 1)
    exact_specificity = 0.0
    for alias in exact_aliases:
        alias_tokens = _raw_keyword_tokens(alias)
        if alias_tokens:
            exact_specificity += sum(_token_specificity(token) for token in alias_tokens) / len(alias_tokens)
    similarity = _base_similarity_score(blob, family)
    specificity = min(2.2, (_FAMILY_SPECIFICITY_INDEX.get(family) or 1.0) / 2.2)

    score = (
        len(exact_aliases) * 5.5
        + multiword_exact_hits * 4.0
        + exact_specificity * 2.4
        + weighted_raw_overlap * 2.0
        + raw_overlap * 1.1
        + raw_bigram_overlap * 2.2
        + stem_overlap * 0.85
        + token_richness * 1.0
        + family_token_overlap * 0.9
        + similarity * 1.1
        + specificity
    )
    try:
        from config.orion_x_absolute_domain_directive import routing_score_adjustment

        score = routing_score_adjustment(blob, family, score)
    except ImportError:
        pass
    return {
        "family": family,
        "score": round(score, 3),
        "matched_aliases": matched_aliases[:6],
        "exact_aliases": exact_aliases[:6],
    }


def rank_domain_candidates(blob: str, *, limit: int = 8) -> List[Dict[str, Any]]:
    normed_blob = _norm(blob)
    if not normed_blob:
        return []
    exact_family = _EXACT_DOMAIN_LOOKUP.get(normed_blob)
    if exact_family:
        return [
            {
                "family": exact_family,
                "score": 999.0,
                "matched_aliases": [normed_blob],
                "exact_aliases": [normed_blob],
            }
        ]
    candidate_families = _candidate_families(normed_blob, limit=max(limit * 3, 18))
    ranked = [_family_evidence_score(normed_blob, family) for family in candidate_families]
    ranked = [row for row in ranked if float(row.get("score") or 0.0) > 0.0]
    ranked = [
        row
        for row in ranked
        if _passes_compound_family_anchor_gate(normed_blob, str(row.get("family") or ""))
    ]
    ranked.sort(key=lambda row: (-float(row.get("score") or 0.0), str(row.get("family") or "")))
    return ranked[:limit]


DOMAIN_LOCK_DEFAULTS: Dict[str, Dict[str, Any]] = {
    "aviation_intelligence": {
        "scalability_assumptions": ["multi_aircraft_density_scaling", "airport_peak_traffic_load"],
        "systems_engineering_assumptions": ["atc_decision_support_loop", "radar_weather_adsb_fusion"],
        "deployment_constraints": ["real_time_rerouting_latency_budget", "safety_critical_failover"],
        "communication_assumptions": ["atc_aircraft_coordination_pipeline"],
        "compute_constraints": ["edge_airport_compute_budget", "control_room_inference_budget"],
        "regulatory_constraints": ["faa_or_equivalent_atm_regulation", "airspace_safety_compliance"],
        "scientific_compatibility_family": "aviation_traffic_intelligence",
    },
    "quantum_ml": {
        "scalability_assumptions": ["qubit_scaling_limit", "simulation_vs_hardware_gap"],
        "systems_engineering_assumptions": ["hybrid_quantum_classical_orchestration"],
        "deployment_constraints": ["qpu_availability", "noise_budget"],
        "communication_assumptions": ["classical_optimizer_to_qpu_control"],
        "compute_constraints": ["qubit_budget", "circuit_depth_budget"],
        "regulatory_constraints": [],
        "scientific_compatibility_family": "quantum_information_science",
    },
    "medical_imaging": {
        "scalability_assumptions": ["site_generalization", "clinical_workflow_latency"],
        "systems_engineering_assumptions": ["clinical_review_loop"],
        "deployment_constraints": ["patient_safety", "hospital_workstation_limits"],
        "communication_assumptions": ["radiology_review_handoff"],
        "compute_constraints": ["clinical_gpu_memory"],
        "regulatory_constraints": ["clinical_governance", "data_privacy"],
        "scientific_compatibility_family": "clinical_imaging_science",
    },
    "cybersecurity": {
        "scalability_assumptions": ["high_event_volume", "soc_triage_scaling"],
        "systems_engineering_assumptions": ["siem_integration", "incident_response_hooks"],
        "deployment_constraints": ["alert_latency_budget"],
        "communication_assumptions": ["analyst_escalation_pipeline"],
        "compute_constraints": ["stream_processing_budget"],
        "regulatory_constraints": ["security_compliance"],
        "scientific_compatibility_family": "security_analytics",
    },
    "financial_fraud": {
        "scalability_assumptions": ["high_transaction_volume"],
        "systems_engineering_assumptions": ["alert_review_and_thresholding"],
        "deployment_constraints": ["decision_latency_budget"],
        "communication_assumptions": ["risk_to_analyst_escalation"],
        "compute_constraints": ["real_time_scoring_budget"],
        "regulatory_constraints": ["financial_compliance", "auditability"],
        "scientific_compatibility_family": "financial_risk_intelligence",
    },
    "graph_financial_risk": {
        "scalability_assumptions": ["temporal_graph_growth"],
        "systems_engineering_assumptions": ["risk_reporting_and_scenario_analysis"],
        "deployment_constraints": ["regulatory_reporting_deadlines"],
        "communication_assumptions": ["risk_to_policy_pipeline"],
        "compute_constraints": ["graph_training_memory_budget"],
        "regulatory_constraints": ["financial_compliance", "systemic_risk_auditability"],
        "scientific_compatibility_family": "financial_graph_intelligence",
    },
    "edge_ai": {
        "scalability_assumptions": ["device_fleet_scaling"],
        "systems_engineering_assumptions": ["on_device_monitoring"],
        "deployment_constraints": ["memory_power_latency_budget"],
        "communication_assumptions": ["periodic_device_sync"],
        "compute_constraints": ["edge_compute_budget"],
        "regulatory_constraints": [],
        "scientific_compatibility_family": "resource_constrained_ai",
    },
    "networking": {
        "scalability_assumptions": ["topology_growth", "traffic_scaling"],
        "systems_engineering_assumptions": ["control_plane_data_plane_split"],
        "deployment_constraints": ["routing_and_qos_limits"],
        "communication_assumptions": ["distributed_network_coordination"],
        "compute_constraints": ["controller_compute_budget"],
        "regulatory_constraints": ["network_policy_constraints"],
        "scientific_compatibility_family": "network_systems",
    },
    "agriculture_food": {
        "scalability_assumptions": ["farm_scale_variation", "seasonal_shift"],
        "systems_engineering_assumptions": ["sensor_to_operator_decision_loop"],
        "deployment_constraints": ["field_device_reliability", "seasonal_operation_windows"],
        "communication_assumptions": ["farm_sensor_network_sync"],
        "compute_constraints": ["edge_or_field_compute_budget"],
        "regulatory_constraints": ["food_safety_or_agricultural_compliance"],
        "scientific_compatibility_family": "agricultural_intelligence",
    },
    "legal_governance": {
        "scalability_assumptions": ["document_corpus_growth", "case_law_evolution"],
        "systems_engineering_assumptions": ["human_legal_review_required"],
        "deployment_constraints": ["traceability_and_auditability"],
        "communication_assumptions": ["analyst_or_counsel_review_handoff"],
        "compute_constraints": ["document_reasoning_budget"],
        "regulatory_constraints": ["legal_and_compliance_requirements"],
        "scientific_compatibility_family": "legal_intelligence",
    },
    "government_policy": {
        "scalability_assumptions": ["public_data_growth", "policy_revision_cycles"],
        "systems_engineering_assumptions": ["human_governance_review"],
        "deployment_constraints": ["public_sector_auditability"],
        "communication_assumptions": ["policy_to_decision_pipeline"],
        "compute_constraints": ["public_service_compute_budget"],
        "regulatory_constraints": ["public_governance_and_compliance"],
        "scientific_compatibility_family": "government_policy_intelligence",
    },
    "defense_systems": {
        "scalability_assumptions": ["multi_sensor_scale", "mission_complexity_growth"],
        "systems_engineering_assumptions": ["mission_command_and_control"],
        "deployment_constraints": ["real_time_tactical_constraints"],
        "communication_assumptions": ["secure_tactical_comms"],
        "compute_constraints": ["mission_compute_budget"],
        "regulatory_constraints": ["security_and_operational_restrictions"],
        "scientific_compatibility_family": "defense_decision_intelligence",
    },
    "ocean_marine": {
        "scalability_assumptions": ["spatial_coverage_growth", "sensor_network_growth"],
        "systems_engineering_assumptions": ["marine_sensor_and_vehicle_stack"],
        "deployment_constraints": ["harsh_environment_resilience"],
        "communication_assumptions": ["underwater_or_maritime_comms"],
        "compute_constraints": ["marine_compute_budget"],
        "regulatory_constraints": ["maritime_and_environmental_rules"],
        "scientific_compatibility_family": "marine_systems_intelligence",
    },
    "geology_mining": {
        "scalability_assumptions": ["survey_area_growth", "subsurface_resolution_scaling"],
        "systems_engineering_assumptions": ["survey_and_simulation_pipeline"],
        "deployment_constraints": ["field_safety_and_reliability"],
        "communication_assumptions": ["remote_sensing_to_operator_pipeline"],
        "compute_constraints": ["geospatial_compute_budget"],
        "regulatory_constraints": ["resource_and_environmental_regulation"],
        "scientific_compatibility_family": "geo_spatial_intelligence",
    },
    "construction_infrastructure": {
        "scalability_assumptions": ["asset_lifecycle_scaling", "city_scale_growth"],
        "systems_engineering_assumptions": ["digital_twin_and_monitoring_stack"],
        "deployment_constraints": ["safety_and_lifecycle_constraints"],
        "communication_assumptions": ["infrastructure_alert_pipeline"],
        "compute_constraints": ["monitoring_compute_budget"],
        "regulatory_constraints": ["building_and_public_safety_codes"],
        "scientific_compatibility_family": "infrastructure_intelligence",
    },
    "retail_business": {
        "scalability_assumptions": ["catalog_growth", "customer_volume_scaling"],
        "systems_engineering_assumptions": ["retail_ops_and_supply_stack"],
        "deployment_constraints": ["inventory_and_latency_constraints"],
        "communication_assumptions": ["supply_chain_and_store_feedback"],
        "compute_constraints": ["commerce_compute_budget"],
        "regulatory_constraints": ["consumer_and_financial_compliance"],
        "scientific_compatibility_family": "retail_business_intelligence",
    },
    "media_creative": {
        "scalability_assumptions": ["content_volume_growth", "audience_scaling"],
        "systems_engineering_assumptions": ["content_pipeline_and_review"],
        "deployment_constraints": ["streaming_and_content_safety_constraints"],
        "communication_assumptions": ["creator_to_platform_pipeline"],
        "compute_constraints": ["media_generation_or_serving_budget"],
        "regulatory_constraints": ["content_policy_and_rights_constraints"],
        "scientific_compatibility_family": "media_creative_intelligence",
    },
    "sports_human_performance": {
        "scalability_assumptions": ["athlete_population_scaling", "wearable_stream_growth"],
        "systems_engineering_assumptions": ["coach_and_analyst_review_loop"],
        "deployment_constraints": ["real_time_feedback_constraints"],
        "communication_assumptions": ["wearable_to_coach_pipeline"],
        "compute_constraints": ["wearable_or_performance_compute_budget"],
        "regulatory_constraints": ["health_and_performance_privacy"],
        "scientific_compatibility_family": "human_performance_intelligence",
    },
    "telecom_systems": {
        "scalability_assumptions": ["subscriber_and_traffic_growth", "network_scale_growth"],
        "systems_engineering_assumptions": ["ran_core_edge_stack"],
        "deployment_constraints": ["sla_and_qos_constraints"],
        "communication_assumptions": ["base_station_and_core_coordination"],
        "compute_constraints": ["telecom_control_budget"],
        "regulatory_constraints": ["telecom_and_spectrum_regulation"],
        "scientific_compatibility_family": "telecom_systems_intelligence",
    },
    "human_systems": {
        "scalability_assumptions": ["user_population_growth", "interaction_complexity_growth"],
        "systems_engineering_assumptions": ["human_in_the_loop_required"],
        "deployment_constraints": ["safety_and_usability_constraints"],
        "communication_assumptions": ["human_ai_feedback_loop"],
        "compute_constraints": ["interactive_system_budget"],
        "regulatory_constraints": ["accessibility_ethics_privacy"],
        "scientific_compatibility_family": "human_centered_intelligence",
    },
    "energy_systems": {
        "scalability_assumptions": ["grid_scale_growth", "distributed_resource_scaling"],
        "systems_engineering_assumptions": ["grid_control_and_monitoring_stack"],
        "deployment_constraints": ["reliability_and_safety_constraints"],
        "communication_assumptions": ["grid_sensor_and_control_pipeline"],
        "compute_constraints": ["energy_control_compute_budget"],
        "regulatory_constraints": ["energy_market_and_grid_regulation"],
        "scientific_compatibility_family": "energy_systems_intelligence",
    },
}


def domain_lock_defaults(family: str) -> Dict[str, Any]:
    return {
        "scalability_assumptions": list((DOMAIN_LOCK_DEFAULTS.get(family) or {}).get("scalability_assumptions") or []),
        "systems_engineering_assumptions": list((DOMAIN_LOCK_DEFAULTS.get(family) or {}).get("systems_engineering_assumptions") or []),
        "deployment_constraints": list((DOMAIN_LOCK_DEFAULTS.get(family) or {}).get("deployment_constraints") or []),
        "communication_assumptions": list((DOMAIN_LOCK_DEFAULTS.get(family) or {}).get("communication_assumptions") or []),
        "compute_constraints": list((DOMAIN_LOCK_DEFAULTS.get(family) or {}).get("compute_constraints") or []),
        "regulatory_constraints": list((DOMAIN_LOCK_DEFAULTS.get(family) or {}).get("regulatory_constraints") or []),
        "scientific_compatibility_family": str((DOMAIN_LOCK_DEFAULTS.get(family) or {}).get("scientific_compatibility_family") or family),
    }


def _topic_semantic_family_lock(blob: str) -> str:
    """High-confidence family locks from mission vocabulary before shallow alias ranking."""
    low = _norm(blob)
    if any(k in low for k in ("retail shelf", "planogram", "store analytics", "shelf analytics")) or (
        "retail" in low and "shelf" in low
    ):
        return "retail_business"
    if any(k in low for k in ("computer vision", "object detection", "semantic segmentation", "multi-camera", "visual inspection")):
        if "computer_vision" in DOMAIN_ALIAS_GROUPS:
            return "computer_vision"
    if "retail" in low and any(k in low for k in ("demand", "forecast", "inventory", "seasonality")):
        return "retail_business"
    if any(k in low for k in ("oceanographic", "ocean current", "marine climate", "marine current", "ocean marine")):
        return "ocean_marine"
    if any(k in low for k in ("contract clause", "regulatory compliance", "legal governance", "statute interpretation", "judicial precedent")):
        return "legal_governance"
    if "legal" in low and any(k in low for k in ("contract", "compliance", "regulatory", "clause", "statute")):
        return "legal_governance"
    if any(k in low for k in ("traffic signal", "corridor congestion", "intersection", "congestion wave")):
        return "urban_transit"
    if "prosthetic" in low and any(k in low for k in ("gait", "orthotic", "limb", "embedded sensor")):
        return "prosthetics_orthotics"
    if any(k in low for k in ("crop yield", "soil moisture", "precision agriculture")) or (
        "satellite" in low and "crop" in low
    ):
        return "agriculture_food"
    if any(k in low for k in ("water treatment", "municipal water", "scada")) and "plant" in low:
        return "water_utilities"
    if any(k in low for k in ("pulmonary embolism", "ct pulmonary")) and any(
        k in low for k in ("pacs", "radiology", "worklist", "triage")
    ):
        return "medical_imaging"
    if any(k in low for k in ("ev charging", "charging load")) and any(
        k in low for k in ("substation", "grid", "distribution network")
    ):
        return "energy_systems"
    return ""


def resolve_domain_family(topic: str, ontology_lock: Optional[Dict[str, Any]] = None) -> str:
    lock = ontology_lock or {}
    candidates = [
        _norm(topic),
        _norm(str(lock.get("registry_key") or "")),
        _norm(str((lock.get("mission_native") or {}).get("registry_key") or "")),
        _norm(str((lock.get("mission_native") or {}).get("mission_native_ontology") or "")),
        _norm(str(lock.get("mission_native_ontology") or "")),
        _norm(str(((lock.get("benchmark_routing") or {}).get("ontology")) or "")),
        _norm(str(((lock.get("benchmark_card") or {}).get("ontology")) or "")),
    ]
    for candidate in candidates[1:]:
        if not candidate:
            continue
        exact = _EXACT_DOMAIN_LOOKUP.get(candidate)
        if exact:
            return exact
        ranked = rank_domain_candidates(candidate, limit=1)
        if ranked and float((ranked[0] or {}).get("score") or 0.0) >= 4.5:
            return str(ranked[0].get("family") or UNRESOLVED_DOMAIN)

    blob = candidates[0]
    semantic_lock = _topic_semantic_family_lock(blob)
    if semantic_lock and semantic_lock in DOMAIN_ALIAS_GROUPS:
        return semantic_lock
    exact = _EXACT_DOMAIN_LOOKUP.get(blob)
    if exact:
        return exact
    ranked = rank_domain_candidates(blob, limit=6)
    if ranked:
        for row in ranked:
            best_family = str(row.get("family") or "")
            if not best_family:
                continue
            if not _passes_compound_family_anchor_gate(blob, best_family):
                continue
            if float(row.get("score") or 0.0) >= 4.5:
                return _semantic_family_override(blob, best_family, ranked)
    return UNRESOLVED_DOMAIN


def _semantic_family_override(topic_blob: str, family: str, ranked: List[Dict[str, Any]]) -> str:
    """Prefer operationally correct families when shallow alias scores misroute."""
    low = str(topic_blob or "").lower()
    ranked_families = {str(row.get("family") or "") for row in ranked if row.get("family")}

    def _mentions(*terms: str) -> bool:
        return any(term in low for term in terms)

    if _mentions(
        "ocean current",
        "oceanographic",
        "marine climate",
        "marine current",
        "buoy assimilation",
        "marine forecasting",
        "vessel traffic",
        "ais fusion",
        "port berth",
    ):
        if family not in {"ocean_marine", "maritime", "port_operations"} and "ocean_marine" in ranked_families:
            return "ocean_marine"

    if _mentions("contract clause", "regulatory compliance", "legal contract", "statute", "judicial precedent"):
        if "legal_governance" in ranked_families:
            return "legal_governance"
        if family not in {"legal_governance", "regulatory_affairs", "regtech"} and "regulatory_affairs" in ranked_families:
            return "regulatory_affairs"

    if _mentions(
        "mine hazard",
        "borehole",
        "subsurface instability",
        "geology mining",
        "mining hazard",
        "autonomous mine",
    ):
        if family not in {"geology_mining", "mining_predictive_maintenance"} and "geology_mining" in ranked_families:
            return "geology_mining"

    if _mentions("breast imaging", "mammograph", "mammography", "bi-rads", "birads") and "medical_imaging" in ranked_families:
        return "medical_imaging"
    if _mentions("breast", "calcification") and _mentions("ultrasound", "lesion", "mammograph") and "medical_imaging" in ranked_families:
        return "medical_imaging"

    if _mentions(
        "lung cancer",
        "lung carcinoma",
        "pulmonary oncology",
        "survival prediction",
        "tumor staging",
    ) and "oncology" in ranked_families:
        return "oncology"

    if _mentions(
        "computer vision",
        "object detection",
        "semantic segmentation",
        "visual inspection",
        "multi-camera",
        "bounding box",
        "video analytics",
        "opencv",
        "yolo",
    ):
        for cv_family in ("computer_vision", "computer_vision_research"):
            if cv_family in ranked_families:
                return cv_family

    if _mentions("retail", "shelf", "store", "planogram", "sku") and "retail_business" in ranked_families:
        return "retail_business"

    if _mentions("construction", "helmet", "safety compliance", "hard hat") and "construction_safety" in ranked_families:
        return "construction_safety"

    if _mentions("pharmaceutical", "vial", "gmp", "fill-level") and any(
        f in ranked_families for f in ("pharma_manufacturing", "pharmaceutical_engineering")
    ):
        for fam in ("pharma_manufacturing", "pharmaceutical_engineering"):
            if fam in ranked_families:
                return fam

    return family
