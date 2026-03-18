from configparser import ConfigParser
from pathlib import Path

def load_config(filename='database.ini', section='suppliers'):
    parser = ConfigParser()
    # Get the config directory path (where this file is located)
    config_dir = Path(__file__).parent
    config_path = config_dir / filename
    parser.read(config_path)

    # get section, default to postgresql
    config = {}
    if parser.has_section(section):
        params = parser.items(section)
        for param in params:
            config[param[0]] = param[1]
    else:
        raise Exception('Section {0} not found in the {1} file'.format(section, filename))

    return config

if __name__ == '__main__':
    config = load_config()
    print(config)