# Installation

## Prerequisites

- Python >= 3.12
- conda (recommended) or pip

## Using pip

Markdown is read through the package [Merismos](https://github.com/esther-poniatowski/merismos). This package must be installed first, from its repository, at the release pinned by Metaplasmos:

<!-- example: none (environment command) -->
```sh
pip install "merismos @ git+https://github.com/esther-poniatowski/merismos.git@d8b2396a9c4330e3d87bf1906e964bc13c58ea08"
pip install git+https://github.com/esther-poniatowski/metaplasmos.git
```

## Using conda

The package is not available yet on the channel `eresthanaconda`. Until it is published there, it should be installed with pip or from source. After its publication, it can be installed with the following command:

<!-- example: none (environment command) -->
```sh
conda install -c https://esther-poniatowski.github.io/eresthanaconda metaplasmos
```

## From Source

1. Clone the repository:

   <!-- example: none (environment command) -->
   ```sh
   git clone https://github.com/esther-poniatowski/metaplasmos.git
   ```

2. Create a dedicated environment and install:

   <!-- example: none (environment command) -->
   ```sh
   cd metaplasmos
   conda env create -f environment.yml
   conda activate metaplasmos
   ```
