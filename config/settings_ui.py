from psychopy import gui

def run_settings_ui() -> dict | None:
    dlg_title = "RUN SETTINGS"

    run_settings_dict = {
        "Participant ID": "",
        "Run Number": "",
        "Fullscreen (y/n)": "",
        "Testing (y/n)": "",
    }

    settings_order = list(run_settings_dict.keys())

    dlg = gui.DlgFromDict(
        dictionary=run_settings_dict,
        order=settings_order,
        title=dlg_title
    )
    if not dlg.OK:
        return None

    settings_output = {
        "participant_id" : run_settings_dict["Participant ID"],
        "run_number" : run_settings_dict["Run Number"],
        "fullscr" : run_settings_dict["Fullscreen (y/n)"].lower() == "y",
        "testing" : run_settings_dict["Testing (y/n)"].lower() == "y",
    }

    return settings_output

if __name__ == "__main__":
    test = run_settings_ui()
    for key, value in test.items():
        print(f"{key} : {value}")