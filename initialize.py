import os

def main():
    # setup .pth file
    print("Setting up .pth file to make sure scripts can be accessed between ")
    project_root = os.path.abspath(os.path.dirname(__file__))
    
    print(f"    Project root: {project_root}")
    
    # get virtual environment
    venv_path = "./.venv"
    
    if os.path.exists(os.path.join(venv_path, 'Lib', 'site-packages')):
        venv_path = os.path.join(venv_path, 'Lib', 'site-packages')
    elif os.path.exists(os.path.join(venv_path, 'lib', 'site-packages')):
        venv_path = os.path.join(venv_path, 'lib', 'site-packages')
    else:
        print("    ERROR: cannot locate virtual environment site-packages folder")
        return

    with open(os.path.join(venv_path, 'project_root.pth'), 'w') as file:
        file.write(project_root)
    
    print(f"    Wrote project root to {venv_path}")

if __name__ == '__main__':
    main()