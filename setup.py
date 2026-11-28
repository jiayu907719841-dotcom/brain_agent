from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="brain_agent",
    version="0.1.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="A brain-inspired small intelligent agent model",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/brain_agent",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
    python_requires=">=3.10",
    install_requires=[
        "torch>=2.1.0",
        "transformers>=4.36.0",
        "accelerate>=0.25.0",
        "bitsandbytes>=0.41.0",
        "langchain>=0.1.0",
        "chromadb>=0.4.0",
        "sentence-transformers>=2.2.0",
        "peft>=0.7.0",
        "pyyaml>=6.0",
        "tqdm>=4.66.0",
        "rich>=13.7.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "black>=23.12.0",
            "flake8>=6.1.0",
            "isort>=5.13.0",
            "mypy>=1.7.0",
        ],
        "inference": [
            "vllm>=0.2.6",
            "optimum>=1.16.0",
        ],
        "web": [
            "gradio>=4.0.0",
            "streamlit>=1.29.0",
            "fastapi>=0.108.0",
        ],
        "monitoring": [
            "wandb>=0.16.0",
            "tensorboard>=2.15.0",
            "psutil>=5.9.0",
            "GPUtil>=1.4.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "brain-agent=core.cli:main",
        ],
    },
)
