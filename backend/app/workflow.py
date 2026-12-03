from __future__ import annotations

import re


def plan_workflow(prompt: str, input_files: list[str]) -> dict:
    text = prompt.lower()
    steps: list[dict] = []
    if any(word in text for word in ("animate", "motion", "smile", "action", "animation", "动作", "微笑", "动画")):
        workflow = "image_to_animated_video"
        steps.append({"type": "image_animation", "motion": "natural smile" if "smile" in text or "微笑" in text else "natural motion"})
    elif any(word in text for word in ("video", "mp4", "视频", "分段", "片段")):
        workflow = "video_process"
        steps.append({"type": "video_process", "edit": prompt})
    elif any(word in text for word in ("background", "clothing", "shirt", "dress", "repair", "inpaint", "背景", "衣服", "服装", "修复")):
        workflow = "image_edit"
        preserve_identity = "identity" in text or "face" in text or "脸" in text or "人物" in text
        edit = {}
        for label, words in (
            ("background", ("background", "背景")),
            ("clothing", ("clothing", "shirt", "dress", "衣服", "服装")),
            ("repair", ("repair", "修复")),
        ):
            if any(word in text for word in words):
                edit[label] = prompt
        steps.append({"type": "image_edit", "preserve_identity": preserve_identity, "edit": edit})
    elif any(word in text for word in ("face", "swap", "replace", "人脸", "换脸")):
        workflow = "face_process"
        steps.append({"type": "face_process", "preserve_authorization_required": True})
    else:
        workflow = "task_confirmation"
        steps.append({"type": "clarify", "message": "No supported operation could be inferred safely"})

    return {
        "workflow": workflow,
        "input_files": input_files,
        "steps": steps,
        "requires_authorization_confirmation": "face" in workflow or "face" in text or "人脸" in text,
        "requires_user_confirmation": True,
        "execution_allowed": workflow != "task_confirmation",
    }
