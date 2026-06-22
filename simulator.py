import json
import random
from ollama import chat
from pydantic import BaseModel, Field
from typing import List

class RegionUpdate(BaseModel):
    region_id: str = Field(description="Must be exactly: REG_NORTH, REG_SOUTH, REG_EAST, REG_WEST, or REG_CENTRAL")
    region_name: str = Field(description="Name of the affected territory/empire")
    what_happened: str = Field(description="A brief 1-2 sentence overview summary of the current status.")
    deep_intelligence_dossier: str = Field(description="A highly detailed, 3-paragraph classified field report detailing infrastructure and military movements.")
    map_color_hex: str = Field(description="Hex color code (e.g., #ff3333, #debf5a, #00ffcc)")
    animation_style: str = Field(description="Choose exactly: 'pulse_danger', 'stable_grow', or 'flicker_collapse'")

class BranchingChoice(BaseModel):
    choice_id: str = Field(description="Unique string tag, e.g., 'CHOICE_1'")
    label: str = Field(description="A short, action-oriented button title (4-6 words)")
    consequence_preview: str = Field(description="A single sentence explaining what action this choice takes.")

class LocalButterflySimulation(BaseModel):
    detected_era: str = Field(description="Name of this alternate era and year")
    core_butterfly_effect: str = Field(description="Concise summary of macro geopolitical shifts.")
    global_tension_score: int = Field(description="Instability rating from 0 to 100.")
    impacted_regions: List[RegionUpdate]
    news_ticker_headlines: List[str] = Field(description="3 breaking news flash headers.")
    future_interventions: List[BranchingChoice] = Field(description="Exactly 3 choices.")

def generate_fallback_data(user_prompt: str) -> str:
    """Guarantees production uptime by creating structured timeline variables if local system is offline."""
    tension = random.randint(40, 95)
    mock_data = {
        "detected_era": f"The Diverged Epoch (Prompt: '{user_prompt[:20]}...')",
        "core_butterfly_effect": f"The timeline adapted dynamically to the intervention point: '{user_prompt}'. Geopolitical trade routes have restructured across all quadrants.",
        "global_tension_score": tension,
        "news_ticker_headlines": [
            "BREAKING: Continental defense grids signal high volatility warning.",
            "MARKET FLASH: Trade blockades active along central shipping lanes.",
            "INTEL REPORT: Unidentified diplomatic movements intercepted."
        ],
        "impacted_regions": [
            {"region_id": "REG_NORTH", "region_name": "Boreal Syndicate", "what_happened": "Mobilizing border defense systems.", "deep_intelligence_dossier": "Industrial output remains high despite tactical supply delays. High command has activated defensive structural reserves across manufacturing lines. Diplomatic ties are currently suspended.", "map_color_hex": "#ff3333", "animation_style": "pulse_danger"},
            {"region_id": "REG_SOUTH", "region_name": "Meridian Coalition", "what_happened": "Experiencing rapid trade expansion.", "deep_intelligence_dossier": "Economic growth metrics are tracking ahead of quarterly estimates. Maritime assets have secured deep-water ports, resulting in infrastructure stability. Domestic consumption scales upward smoothly.", "map_color_hex": "#00ffcc", "animation_style": "stable_grow"},
            {"region_id": "REG_EAST", "region_name": "Levant Domain", "what_happened": "Severe power grid fluctuations reported.", "deep_intelligence_dossier": "Resource distribution networks are experiencing systemic failures. Political friction within industrial zones continues to present administrative obstacles. Command protocols remain defensive.", "map_color_hex": "#debf5a", "animation_style": "flicker_collapse"},
            {"region_id": "REG_WEST", "region_name": "Occident Republic", "what_happened": "Consolidating regional maritime laws.", "deep_intelligence_dossier": "Coastal defense updates have neutralized local infrastructure threats. Commercial traffic scales uniformly along western channels. Strategic stockpiles are confirmed stable.", "map_color_hex": "#00ffcc", "animation_style": "stable_grow"},
            {"region_id": "REG_CENTRAL", "region_name": "Core Regency", "what_happened": "Administrative restructuring underway.", "deep_intelligence_dossier": "Central oversight authorities are reassessing resource allocation frameworks. Market indexes indicate mild vulnerability to external policy changes. Security presence has doubled.", "map_color_hex": "#debf5a", "animation_style": "flicker_collapse"}
        ],
        "future_interventions": [
            {"choice_id": "CHOICE_A", "label": f"Enforce Maritime Sanctions", "consequence_preview": "Restricts trade flow but increases defense readiness."},
            {"choice_id": "CHOICE_B", "label": f"Subsidize Industrial Infrastructure", "consequence_preview": "Stabilizes energy assets at the cost of global currency reserves."},
            {"choice_id": "CHOICE_C", "label": f"Deploy Diplomatic Delegations", "consequence_preview": "Reduces total tension score but shifts regional border definitions."}
        ]
    }
    return json.dumps(mock_data)

def run_local_history_simulation(user_prompt: str, current_history_state: str = None):
    try:
        response = chat(
            model='llama3.2',
            messages=[
                {'role': 'system', 'content': "Return only raw, valid JSON matching the requested schema. Advance history organically."},
                {'role': 'user', 'content': f"Divergence: {user_prompt}. State: {current_history_state}"}
            ],
            format=LocalButterflySimulation.model_json_schema(),
            options={'temperature': 0.6, 'num_predict': 1500}
        )
        return response.message.content
    except Exception:
        # Graceful fallback handler ensures the application layout never crashes
        return generate_fallback_data(user_prompt)