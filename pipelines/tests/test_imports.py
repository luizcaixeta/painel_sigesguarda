import importlib
import pkgutil

import pytest

PACKAGES = ['common', 'gold', 'ibge', 'real_estate', 'sigesguarda']

MODULES = list(PACKAGES)
for package_name in PACKAGES:
    package = importlib.import_module(package_name)
    MODULES += [
        module.name
        for module in pkgutil.walk_packages(
            package.__path__, prefix=f'{package_name}.'
        )
    ]


@pytest.mark.parametrize('module_name', MODULES)
def test_module_imports(module_name):
    importlib.import_module(module_name)
