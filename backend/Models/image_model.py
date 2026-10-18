import torch
from diffusers import StableDiffusionPipeline

device = "mps" if torch.backends.mps.is_available() else "cpu"

model_id = "kamillaova/MeinaMix"

pipe = StableDiffusionPipeline.from_pretrained(
    model_id,
    torch_dtype=torch.float16 if device == "mps" else torch.float32,
    use_safetensors=True
).to(device)

pipe.enable_attention_slicing()


def generate_anime_image(user_prompt):
    prompt = (
        "masterpiece, best quality, anime illustration, "
        "clean lineart, beautiful detailed eyes, "
        f"{user_prompt}"
    )

    negative_prompt = (
        "worst quality, low quality, blurry, "
        "bad anatomy, distorted face, extra fingers"
    )

    image = pipe(
        prompt=prompt,
        negative_prompt=negative_prompt,
        num_inference_steps=20,
        guidance_scale=7.0,
        width=512,
        height=512
    ).images[0]

    return image

