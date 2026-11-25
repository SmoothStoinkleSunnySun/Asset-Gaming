import addon_utils


def is_addon_enabled(addon_name: str):
    for module in addon_utils.modules():
        if addon_name in module.__name__:
            is_enabled, is_loaded = addon_utils.check(module.__name__)
            return is_enabled

    return False
