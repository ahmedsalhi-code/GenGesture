from setuptools import setup, find_packages

setup(
    name="gesturedeck",
    version="1.0.0",
    description="Vision-Based Desktop Control System via Hand Gesture Recognition",
    author="GestureDeck Team",
    packages=find_packages(),
    python_requires=">=3.10",
    install_requires=[
        "opencv-python>=4.8.0",
        "mediapipe>=0.10.0",
        "pyautogui>=0.9.54",
        "pynput>=1.7.6",
        "numpy>=1.24.0",
    ],
    extras_require={
        "full": ["scipy>=1.11.0"],
        "dev":  ["pytest>=7.4.0"],
    },
    entry_points={
        "console_scripts": [
            "gesturedeck=main:main",
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3.10",
        "Operating System :: OS Independent",
        "Topic :: Human Machine Interfaces",
        "Topic :: Scientific/Engineering :: Image Recognition",
    ],
)
