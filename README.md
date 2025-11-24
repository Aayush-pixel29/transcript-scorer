# 🎯 AI-Powered Transcript Scoring System

This project implements an advanced AI-powered tool for analyzing and scoring spoken communication skills from a transcript text. It fulfills the requirements of the Nirmaan AI Intern Case Study by combining **Rule-based**, **NLP-based**, and **Data-driven Rubric Weighting** methods to generate a final score (0-100) and detailed per-criterion feedback.

The application is built using **Python** and **Streamlit** for a simple, interactive web interface.

## 🚀 Live Application & Demonstration

| Type | Link | Notes |
| :--- | :--- | :--- |
| **Deployed App** | `http://localhost:8502/` | Live application hosted on Streamlit Cloud. |
| **Video Demo** | `https://drive.google.com/drive/folders/14iF-jmkAKgAoA4UsQMQPSITuxtfqYR7w?usp=sharing` | A ~2-minute video demonstrating local run and analysis. |

---

## 🛠️ Tech Stack

* **Frontend/Web App:**  **Streamlit** (Python web framework)
* **Backend/Logic:** **Python**
* **Scoring Core:**
    * **Rule-based Logic:** Python's `re` (Regex) for keyword matching, greetings/closings, and basic grammar checks.
    * **NLP-based Analysis:** Simplified **Sentiment Analysis** using curated positive/negative word lists (as a proxy for semantic scoring required by the case study).
    * **Data-Driven:** Calculation of **TTR** (Type-Token Ratio) and **WPM** (Words Per Minute) for metric scoring.

---

## 📋 Local Setup Guide

Follow these steps to get the application running on your local machine using VS Code.

### Prerequisites

* ✅ **Python 3.8+**
* ✅ **VS Code**
* ✅ **Git**

### Steps

1.  **Clone the Repository:**
    ```bash
    git clone [https://github.com/YOUR_USERNAME/transcript-scorer.git](https://github.com/YOUR_USERNAME/transcript-scorer.git)
    cd transcript-scorer
    ```

2.  **Create and Activate Virtual Environment:**
    * **Windows:**
        ```bash
        python -m venv venv
        venv\Scripts\activate
        ```
    * **Mac/Linux:**
        ```bash
        python3 -m venv venv
        source venv/bin/activate
        ```

3.  **Install Dependencies:**
    The necessary packages are listed in `requirements.txt`.
    ```bash
    pip install -r requirements.txt
    ```

4.  **Run the Application:**
    ```bash
    streamlit run app.py
    ```
    Your application should now be accessible in your web browser at `http://localhost:8501`.

---

## 📊 Scoring Methodology & Formula

The tool calculates a final score (0-100) as a **weighted average** of five criteria defined in the rubric. The implementation combines the three required scoring approaches: Rule-based, NLP-based, and Data/Rubric-driven weighting.

The **Final Score** is calculated using the formula:
$$Final Score = \sum_{i=1}^{5} (Criterion\ Score_{i} \times Criterion\ Weight_{i})$$

### Detailed Criteria Breakdown

The `app.py` logic implements the following scoring mechanisms:

| Criterion | Weight | Scoring Approach | Logic Implemented |
| :--- | :--- | :--- | :--- |
| **Content & Relevance** | **25%** | **Rule-based** / Data-driven | Keyword match and word count length adequacy. |
| **Communication Skills** | **20%** | Rule-based / **Data-driven** | Combines Grammar Score (rule-based error counting) and TTR (Type-Token Ratio for vocabulary richness). |
| **Professional Etiquette** | **15%** | **Rule-based** | Checks for the presence of common salutations (Greeting) and sign-offs (Closing). |
| **Engagement & Tone** | **20%** | **NLP-based** (Simplified Semantic) | Sentiment score based on a count of positive vs. negative words (acts as a semantic similarity proxy). |
| **Technical Accuracy** | **20%** | **Data-driven** / Rule-based | Speech Rate (WPM) compared against an optimal range and Filler Word Rate (Rule-based check). |

## 💡 Quick Commands

| Task | Command (Mac/Linux) | Command (Windows) |
| :--- | :--- | :--- |
| **Start App** | `streamlit run app.py` | `streamlit run app.py` |
| **Activate Venv** | `source venv/bin/activate` | `venv\Scripts\activate` |
| **Deactivate Venv** | `deactivate` | `deactivate` |
| **Update Dependencies** | `pip freeze > requirements.txt` | `pip freeze > requirements.txt` |
| **Push Changes** | `git push origin main` | `git push origin main` |

