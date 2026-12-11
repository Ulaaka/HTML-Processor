
def create_id_name(page_name):
    visual_types = [
        "date_range",
        "dropdown",
        "graph",
        "slider",
        "scroll",
        "download_button",
        "download",
        "blocks",
        "table",
        "search",
        "accordion",
    ]
    return {i: f"i_{page_name}_{i}" for i in visual_types}