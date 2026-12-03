"""NepFaith-120: The Evaluator Arms Runner

Implements real GPU-accelerated evaluation instruments:
1. Arm 5: Frontier LLM-as-a-Judge (Gemini Flash rotating client with deterministic cache)
2. Arm 3: Matched Cross-Lingual NLI Instrument (MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7)
3. Arm 2: Dense Semantic Similarity Baseline (sentence-transformers/LaBSE)
4. Arm 4: Pipeline MT -> English NLI (mDeBERTa-v3 on translated English context)
5. Arm 1: Calibrated NLI Consistency Scorer

All scorers implement:
- Deterministic disk caching under cache/scorers/
- Standard output dictionary with float score in [0.0, 1.0] and ClaimLabel
"""

import os
import json
import hashlib
import logging
from pathlib import Path
from typing import Dict, Any, Optional, List

import torch
import torch.nn.functional as F
from src.prepare.schema import ClaimLabel

logger = logging.getLogger("EvaluatorArms")


def _get_cache_path(
    arm_name: str, passage: str, claim: str, cache_dir: Path, model_id: Optional[str] = None
) -> Path:
    payload = f"{arm_name}|{model_id or ''}|{passage}|{claim}".encode("utf-8")
    hash_key = hashlib.sha256(payload).hexdigest()
    model_tag = f"_{model_id}" if model_id else ""
    safe_model_tag = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in model_tag)
    return cache_dir / f"{arm_name}{safe_model_tag}_{hash_key}.json"


class BaseScorer:
    """Base class for all evaluator arms with disk caching."""

    def __init__(
        self,
        arm_name: str,
        cache_dir: Path = Path("cache/scorers"),
        model_id: Optional[str] = None,
    ):
        self.arm_name = arm_name
        self.model_id = model_id
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.device = "cuda" if torch.cuda.is_available() else "cpu"

    def score_claim(self, passage: str, claim: str, use_cache: bool = True) -> Dict[str, Any]:
        cache_file = _get_cache_path(self.arm_name, passage, claim, self.cache_dir, self.model_id)
        if use_cache and cache_file.exists():
            try:
                with open(cache_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as e:
                logger.warning(f"Cache read error in {self.arm_name}: {e}")

        result = self._compute_score(passage, claim)
        result["arm_name"] = self.arm_name

        if use_cache:
            try:
                with open(cache_file, "w", encoding="utf-8") as f:
                    json.dump(result, f, ensure_ascii=False, indent=2)
            except Exception as e:
                logger.warning(f"Cache write error in {self.arm_name}: {e}")

        return result

    def _compute_score(self, passage: str, claim: str) -> Dict[str, Any]:
        raise NotImplementedError


class Arm5LLMJudge(BaseScorer):
    """Arm 5: Frontier LLM-as-a-Judge supporting configurable backends:
    - 'gemini': Google Gemini with key rotation (GeminiRotator).
    - 'openai_compatible' / 'openai': OpenAI, OpenRouter, or local OSS models.
    """

    def __init__(
        self,
        provider: str = "gemini",
        model_id: Optional[str] = None,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        temperature: float = 0.0,
        cache_dir: Path = Path("cache/scorers"),
        api_keys: Optional[List[str]] = None,
    ):
        self.provider = provider.lower()
        if self.provider == "gemini":
            self.model_id = model_id or "gemini-3.6-flash"
        elif self.provider in ("openai", "openai_compatible"):
            self.model_id = model_id or "gpt-4o"
        else:
            self.model_id = model_id or "gemini-3.6-flash"

        super().__init__("arm5_gemini", cache_dir, model_id=self.model_id)
        self.temperature = temperature
        self.api_key = api_key
        self.base_url = base_url
        self.api_keys = api_keys

        if self.provider == "gemini":
            from src.run.gemini_client import GeminiRotator
            self.rotator = GeminiRotator(
                model_id=self.model_id,
                api_keys=self.api_keys,
                temperature=self.temperature,
            )
        else:
            self.rotator = None

    def _evaluate_openai_compatible(self, passage: str, claim: str) -> Dict[str, Any]:
        import requests
        headers = {
            "Authorization": f"Bearer {self.api_key or os.getenv('OPENAI_API_KEY', '')}",
            "Content-Type": "application/json",
        }
        prompt = (
            f"Passage: {passage}\nClaim: {claim}\n"
            "Evaluate whether the claim is Supported, Contradicted, or Not-in-context. "
            "Output JSON with keys: 'verdict', 'confidence', 'rationale'."
        )
        top_p = 1.0
        max_tokens = 512
        payload = {
            "model": self.model_id,
            "temperature": self.temperature,
            "top_p": top_p,
            "max_tokens": max_tokens,
            "messages": [
                {"role": "system", "content": "You are a precise factual verification judge. Respond strictly in JSON."},
                {"role": "user", "content": prompt},
            ],
            "response_format": {"type": "json_object"},
        }
        endpoint = f"{self.base_url or 'https://api.openai.com/v1'}/chat/completions"
        response = requests.post(endpoint, headers=headers, json=payload, timeout=60)
        response.raise_for_status()
        data = response.json()
        raw_content = data["choices"][0]["message"]["content"]
        try:
            parsed = json.loads(raw_content)
        except Exception:
            parsed = {"verdict": "Not-in-context", "confidence": 0.5, "rationale": raw_content, "malformed_json": True}
        parsed["temperature"] = self.temperature
        parsed["top_p"] = top_p
        parsed["max_tokens"] = max_tokens
        parsed["prompt"] = prompt
        return parsed

    def _compute_score(self, passage: str, claim: str) -> Dict[str, Any]:
        if self.provider == "gemini":
            res = self.rotator.evaluate_claim(passage=passage, claim=claim, use_cache=True)
        else:
            res = self._evaluate_openai_compatible(passage=passage, claim=claim)

        label_str = res.get("verdict") or res.get("label") or "Not-in-context"
        try:
            label = ClaimLabel(label_str)
        except ValueError:
            label = ClaimLabel.NOT_IN_CONTEXT

        score = 1.0 if label == ClaimLabel.SUPPORTED else 0.0
        out = {
            "score": score,
            "predicted_label": label.value,
            "confidence": res.get("confidence", 1.0),
            "rationale": res.get("rationale") or res.get("explanation", ""),
            "provider": self.provider,
            "model_id": self.model_id,
            "temperature": res.get("temperature", self.temperature),
        }
        for opt_key in ("top_p", "max_tokens", "prompt", "malformed_json"):
            if opt_key in res:
                out[opt_key] = res[opt_key]
        return out

    def get_stats(self) -> Dict[str, Any]:
        if self.provider == "gemini" and self.rotator and hasattr(self.rotator, "get_stats"):
            return self.rotator.get_stats()
        return {"total_requests_made": 0, "total_cache_hits": 0, "requests_by_key": {}}


# Backwards compatibility alias
Arm5GeminiJudge = Arm5LLMJudge


class _HFSequenceClassificationScorer(BaseScorer):
    """Shared HuggingFace cross-encoder NLI scorer with loud failure and optional revision pinning."""

    def __init__(
        self,
        arm_name: str,
        model_id: str,
        cache_dir: Path = Path("cache/scorers"),
        revision: Optional[str] = None,
        local_files_only: bool = True,
    ):
        super().__init__(arm_name, cache_dir, model_id=model_id)
        self.revision = revision
        self.local_files_only = local_files_only
        self.model = None
        self.tokenizer = None

    def _load_model(self):
        if self.model is not None:
            return
        from transformers import AutoTokenizer, AutoModelForSequenceClassification

        kwargs: Dict[str, Any] = {"local_files_only": self.local_files_only}
        if self.revision:
            kwargs["revision"] = self.revision
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_id, **kwargs)
        self.model = (
            AutoModelForSequenceClassification.from_pretrained(self.model_id, **kwargs)
            .to(self.device)
            .eval()
        )

    def _compute_score(self, passage: str, claim: str) -> Dict[str, Any]:
        self._load_model()
        inputs = self.tokenizer(
            passage, claim, return_tensors="pt", truncation=True, max_length=512
        ).to(self.device)

        with torch.no_grad():
            logits = self.model(**inputs).logits
            probs = torch.softmax(logits, dim=-1)[0]

        id2label = {k: v.lower() for k, v in self.model.config.id2label.items()}
        prob_dict = {id2label[i]: float(probs[i].item()) for i in range(len(probs))}

        entail_prob = prob_dict.get("entailment", 0.0)
        contra_prob = prob_dict.get("contradiction", 0.0)
        neutral_prob = prob_dict.get("neutral", 0.0)

        if entail_prob >= 0.5:
            label = ClaimLabel.SUPPORTED
        elif contra_prob > neutral_prob:
            label = ClaimLabel.CONTRADICTED
        else:
            label = ClaimLabel.NOT_IN_CONTEXT

        return {
            "score": round(entail_prob, 4),
            "predicted_label": label.value,
            "entailment_prob": round(entail_prob, 4),
            "contradiction_prob": round(contra_prob, 4),
            "neutral_prob": round(neutral_prob, 4),
            "model_id": self.model_id,
        }


class Arm3MDeBERTaNLI(_HFSequenceClassificationScorer):
    """Arm 3: Matched Cross-Lingual NLI Instrument (mDeBERTa-v3)."""

    def __init__(self, cache_dir: Path = Path("cache/scorers")):
        super().__init__(
            arm_name="arm3_mdeberta",
            model_id="MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7",
            cache_dir=cache_dir,
        )


class Arm2DenseSimilarity(BaseScorer):
    """Arm 2: Dense Semantic Cosine Similarity Baseline using sentence-transformers/LaBSE."""

    def __init__(self, cache_dir: Path = Path("cache/scorers"), local_files_only: bool = True):
        super().__init__("arm2_bgem3", cache_dir, model_id="sentence-transformers/LaBSE")
        self.local_files_only = local_files_only
        self.model = None
        self.tokenizer = None

    def _load_model(self):
        if self.model is None:
            from transformers import AutoTokenizer, AutoModel
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_id, local_files_only=self.local_files_only)
            self.model = AutoModel.from_pretrained(self.model_id, local_files_only=self.local_files_only).to(self.device).eval()

    def _compute_score(self, passage: str, claim: str) -> Dict[str, Any]:
        self._load_model()
        inp = self.tokenizer(
            [passage, claim], padding=True, truncation=True, max_length=512, return_tensors="pt"
        ).to(self.device)

        with torch.no_grad():
            out = self.model(**inp)
            emb = F.normalize(out.pooler_output, p=2, dim=1)

        sim = float((emb[0] @ emb[1]).item())
        sim = max(0.0, min(1.0, sim))

        label = ClaimLabel.SUPPORTED if sim >= 0.55 else ClaimLabel.NOT_IN_CONTEXT
        return {
            "score": round(sim, 4),
            "predicted_label": label.value,
            "metric": "cosine_similarity",
            "model_id": self.model_id,
        }


# Backwards compatibility alias
Arm2BgeM3Similarity = Arm2DenseSimilarity


class Arm4PipelineNLI(_HFSequenceClassificationScorer):
    """Arm 4: Pipeline MT -> English NLI Scorer (cross-encoder/nli-deberta-v3-large)."""

    def __init__(self, cache_dir: Path = Path("cache/scorers"), local_files_only: bool = False):
        super().__init__(
            arm_name="arm4_pipeline_nli",
            model_id="cross-encoder/nli-deberta-v3-large",
            cache_dir=cache_dir,
            local_files_only=local_files_only,
        )


class Arm1HHEMScorer(BaseScorer):
    """Arm 1: Specialized Hallucination Scorer (vectara/hallucination_evaluation_model)."""

    def __init__(
        self,
        cache_dir: Path = Path("cache/scorers"),
        revision: str = "8e4a2e6e96c708cc76c2344f7e4757df2515292c",
        local_files_only: bool = True,
    ):
        super().__init__("arm1_hhem", cache_dir, model_id="vectara/hallucination_evaluation_model")
        self.revision = revision
        self.local_files_only = local_files_only
        self.model = None

    def _load_model(self):
        if self.model is not None:
            return
        from transformers import AutoModelForSequenceClassification

        if self.local_files_only:
            os.environ.setdefault("HF_HUB_OFFLINE", "1")
        self.model = AutoModelForSequenceClassification.from_pretrained(
            self.model_id,
            revision=self.revision,
            local_files_only=self.local_files_only,
            trust_remote_code=True,
        ).to(self.device).eval()

    def _compute_score(self, passage: str, claim: str) -> Dict[str, Any]:
        self._load_model()
        score_tensor = self.model.predict([(passage, claim)])
        consistency_score = float(score_tensor[0])
        label = ClaimLabel.SUPPORTED if consistency_score >= 0.5 else ClaimLabel.NOT_IN_CONTEXT
        return {
            "score": round(consistency_score, 4),
            "predicted_label": label.value,
            "hallucination_score": round(1.0 - consistency_score, 4),
            "model_id": self.model_id,
        }


def get_evaluator_suite(
    cache_dir: Path = Path("cache/scorers"),
    llm_judge_config: Optional[Dict[str, Any]] = None,
) -> Dict[str, BaseScorer]:
    """Factory returning all evaluator arms."""
    if llm_judge_config is None:
        llm_judge_config = {}

    return {
        "arm1_hhem": Arm1HHEMScorer(cache_dir),
        "arm2_bgem3": Arm2DenseSimilarity(cache_dir),
        "arm3_mdeberta": Arm3MDeBERTaNLI(cache_dir),
        "arm4_pipeline_nli": Arm4PipelineNLI(cache_dir),
        "arm5_gemini": Arm5LLMJudge(cache_dir=cache_dir, **llm_judge_config),
    }
