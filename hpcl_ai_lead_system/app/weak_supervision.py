def generate_weak_label(lead):
    industry = lead.industry.lower()
    signal = lead.signal_type.lower()

    if industry == "infrastructure" and signal == "tender":
        return "Bitumen"

    if industry in ["power", "manufacturing", "cement", "steel"]:
        return "HSD_LDO"

    if industry == "chemicals":
        return "Hexane"

    return "Unknown"