from setuptools import setup, find_packages

setup(
    name="mypackage",
    version="1.0.0",
    license="MIT",
    description="A package for ingesting, processing, and validating agricultural and weather survey data.",
    long_description=open("README.md", encoding="utf-8").read(),
    packages=find_packages(exclude=["tests*"]),
    install_requires=[
        "pandas",
        "numpy",
        "sqlalchemy",
        "requests"
    ],
    python_requires=">=3.8",
    url="https://github.com/Rouaia/mypackage",
    author="Rouaia Abdelmonim",
    author_email="rouaiaiseid12345@gmail.com",

)