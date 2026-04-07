from .inpaint_cropandstitch import InpaintCropImproved
from .inpaint_cropandstitch import InpaintStitchImproved
from .inpaint_cropandstitch import InpaintStitchFull

WEB_DIRECTORY = "js"

NODE_CLASS_MAPPINGS = {
    "InpaintCropImproved": InpaintCropImproved,
    "InpaintStitchImproved": InpaintStitchImproved,
    "InpaintStitchFull": InpaintStitchFull,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "InpaintCropImproved": "✂️ Inpaint Crop",
    "InpaintStitchImproved": "✂️ Inpaint Stitch",
    "InpaintStitchFull": "✂️ Inpaint Stitch Full",
}

__all__ = ['NODE_CLASS_MAPPINGS', 'NODE_DISPLAY_NAME_MAPPINGS']
