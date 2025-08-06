from setuptools import setup, find_packages

setup(
    name="superliquidity-test",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "aiohttp>=3.8.0",
        "python-dotenv>=0.19.0",
    ],
    author="WidePiper Team",
    author_email="team@widepiper.com",
    description="A library for testing superliquidity concepts using GitHub reputation",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    url="https://github.com/widepiper/superliquidity-test",
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.8",
)