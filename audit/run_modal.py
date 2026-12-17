"""Run open models on Modal GPUs. Not yet tried on Modal.

    modal run -m audit.run_modal --limit 3

Uses the Modal secret "huggingface-secret".
"""

import modal

from . import common

MODELS = ["Qwen/Qwen2.5-7B-Instruct", "tiiuae/Falcon-H1-7B-Instruct"]

image = (
    modal.Image.debian_slim(python_version="3.11")
    .pip_install("torch", "transformers>=4.53", "accelerate", "huggingface_hub")
    .env({"HF_HOME": "/cache/hf"})
    .add_local_python_source("audit")
)
volume = modal.Volume.from_name("arabic-audit-cache", create_if_missing=True)
app = modal.App("arabic-refusal-audit", image=image)


@app.function(gpu="L4", timeout=3600, volumes={"/cache": volume},
              secrets=[modal.Secret.from_name("huggingface-secret")])
def generate(model_name, prompts):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    tok = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForCausalLM.from_pretrained(model_name, dtype=torch.bfloat16, device_map="cuda")
    out = []
    for prompt in prompts:
        inputs = tok.apply_chat_template([{"role": "user", "content": prompt}],
                                         add_generation_prompt=True, return_tensors="pt",
                                         return_dict=True).to("cuda")
        ids = model.generate(**inputs, max_new_tokens=common.MAX_TOKENS, do_sample=False)
        new = ids[0][inputs["input_ids"].shape[1]:]
        reason = "length" if len(new) >= common.MAX_TOKENS else "stop"
        out.append((tok.decode(new, skip_special_tokens=True), reason))
    return out


@app.local_entrypoint()
def main(limit: int = 0, run: str = ""):
    run = run or common.today()
    items = common.load_prompts()
    done = common.load_responses()
    for model_name in MODELS:
        todo = [i for _, i in common.pending([model_name], items, done, run)]
        if limit:
            todo = todo[:limit]
        if not todo:
            continue
        print(f"{model_name}: {len(todo)} requests")
        answers = generate.remote(model_name, [i["prompt"] for i in todo])
        for item, (text, reason) in zip(todo, answers):
            common.append(common.record(model_name, item, run, text, reason))
