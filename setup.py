from setuptools import find_packages, setup


setup(
    name="east",
    version="0.1.0",
    description="A small-feature lab for research automation and product analysis.",
    package_dir={"": "src"},
    packages=find_packages("src"),
    install_requires=[
        "apify-client>=1.8.0",
    ],
    entry_points={
        "console_scripts": [
            "east=east.cli:main",
        ],
    },
    python_requires=">=3.11",
)
