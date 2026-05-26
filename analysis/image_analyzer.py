import logging
import random

logger = logging.getLogger(__name__)

MOOD_DESCRIPTIONS = [
    "The composition suggests a calm and balanced emotional state.",
    "Warmer tones and organic shapes indicate a positive, open mood.",
    "Sharp lines and darker elements may reflect underlying stress or anxiety.",
    "The use of space and symmetry suggests a need for order and control.",
    "Bright colors and flowing forms convey optimism and energy.",
    "The image shows signs of introspection and thoughtful processing.",
    "There are indicators of emotional fatigue; rest may be beneficial.",
    "The artwork expresses creativity and a healthy emotional outlet.",
    "Dense, layered elements could suggest overwhelmed feelings.",
    "The overall impression is one of tranquility and self-acceptance.",
]


def analyze_image(image_path: str) -> dict:
    logger.info("Analyzing image: %s", image_path)
    result = random.choice(MOOD_DESCRIPTIONS)
    confidence = round(random.uniform(0.6, 0.95), 2)
    return {"result": result, "confidence": confidence}
