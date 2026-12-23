"""Settings you are likely to change: models, teams and timings."""

COOLDOWN = 60          # seconds an agent rests after a 429 rate-limit error
AUTH_COOLDOWN = 600    # seconds an agent rests after a 401/402/403 error
RETRY_CODES = {500, 502, 503, 504}  # 429 is not retried: it wastes free requests
FALLBACK_MODEL = "openrouter/free"  # backup when an agent's own model fails
DEFAULT_BASE_URL = "https://openrouter.ai/api/v1"

# key: (label, icon, model ID)
AGENTS = {
    "nemotron_ultra": ("Nemotron 3 Ultra", "🧠", "nvidia/nemotron-3-ultra-550b-a55b:free"),
    "intellect": ("INTELLECT-4", "💭", "prime-intellect/intellect-4:free"),
    "glm_flash": ("GLM 5.3 Flash", "🛠️", "z-ai/glm-5.3-flash:free"),
    "nemotron_vl": ("Nemotron 3.5 Super VL", "💻", "nvidia/nemotron-3.5-super-vl:free"),
    "flint": ("Flint v1.1", "🔍", "recursive/flint-v1.1:free"),
    "nemotron_light": ("Nemotron 3.5 Lightning", "✅", "nvidia/nemotron-3.5-lightning:free"),
}

# Teams (use the keys from AGENTS)
THINKERS = ["nemotron_ultra", "intellect"]
CODERS = ["glm_flash", "nemotron_vl"]
REVIEWERS = ["flint", "nemotron_light"]
ROUTERS = ["nemotron_light", "flint"]  # quick jobs: sorting and small talk
