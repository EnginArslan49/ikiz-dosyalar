import sys

# Proje klasöründe __pycache__ oluşmaması için diğer modüllerden önce ayarlanır.
sys.dont_write_bytecode = True

from application import runApplication

if __name__ == "__main__":
    sys.exit(runApplication())
