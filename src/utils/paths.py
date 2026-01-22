def project_path(directory: str) -> str:
    from pathlib import Path

    base_dir = Path(__file__).resolve().parent.parent.parent

    match directory:
        case "base": 
            return base_dir
        
        case "stimuli": 
            return base_dir / "stimuli"
        
        case "logs": 
            return base_dir / "logs"

        case "utils": 
            return base_dir / "src" / "utils"
        
        case "config": 
            return base_dir / "config"

        case _:
            raise ValueError(f"INVALID PATH {directory}")