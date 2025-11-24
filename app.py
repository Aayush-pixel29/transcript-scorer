import streamlit as st
import re
import json
from collections import Counter

# Page config
st.set_page_config(
    page_title="Transcript Scoring System",
    page_icon="🎯",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 2rem 0;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin-bottom: 1rem;
    }
    .score-badge {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
    }
    .score-green { color: #10b981; }
    .score-yellow { color: #f59e0b; }
    .score-red { color: #ef4444; }
</style>
""", unsafe_allow_html=True)

# Rubric configuration
RUBRIC_CRITERIA = {
    "Content & Relevance": {
        "weight": 0.25,
        "keywords": ["customer", "help", "assist", "service", "support", "issue", "problem", "order"],
        "min_words": 50,
        "description": "Addresses customer needs effectively with relevant information"
    },
    "Communication Skills": {
        "weight": 0.20,
        "description": "Grammar, vocabulary richness, and clarity of expression"
    },
    "Professional Etiquette": {
        "weight": 0.15,
        "description": "Professional tone, proper salutation and closing"
    },
    "Engagement & Tone": {
        "weight": 0.20,
        "description": "Positive sentiment and engaging communication style"
    },
    "Technical Accuracy": {
        "weight": 0.20,
        "description": "Speech rate, minimal filler words, proper pacing"
    }
}

FILLER_WORDS = ['um', 'uh', 'like', 'you know', 'so', 'actually', 'basically', 
                'literally', 'kind of', 'sort of', 'i mean', 'you see']

POSITIVE_WORDS = ['great', 'excellent', 'happy', 'pleased', 'wonderful', 'fantastic',
                  'help', 'assist', 'support', 'thank', 'appreciate', 'welcome',
                  'glad', 'perfect', 'absolutely', 'certainly']

NEGATIVE_WORDS = ['bad', 'poor', 'terrible', 'angry', 'frustrated', 'disappointed',
                  'unfortunately', 'sorry', 'problem', 'issue', 'error']

def calculate_word_stats(text):
    """Calculate word-level statistics"""
    words = re.findall(r'\b\w+\b', text.lower())
    unique_words = set(words)
    
    return {
        'word_count': len(words),
        'unique_words': len(unique_words),
        'ttr': len(unique_words) / len(words) if words else 0,
        'words': words
    }

def calculate_grammar_score(text):
    """Calculate grammar score (simplified version)"""
    # Count common grammar issues
    errors = 0
    
    # Check for lowercase 'i'
    errors += len(re.findall(r'\bi\b', text))
    
    # Check for multiple spaces
    errors += len(re.findall(r'\s{2,}', text))
    
    # Check for missing space after punctuation
    errors += len(re.findall(r'[.!?,][a-zA-Z]', text))
    
    # Check for repeated words
    words = text.lower().split()
    for i in range(len(words) - 1):
        if words[i] == words[i + 1]:
            errors += 1
    
    stats = calculate_word_stats(text)
    errors_per_hundred = (errors / stats['word_count']) * 100 if stats['word_count'] > 0 else 0
    
    # Apply formula: Score = 1 - min(errors_per_100 / 10, 1)
    score = max(0, 1 - min(errors_per_hundred / 10, 1))
    
    return score, errors

def calculate_filler_rate(words):
    """Calculate filler word rate"""
    filler_count = sum(1 for word in words if word in FILLER_WORDS)
    return (filler_count / len(words)) if words else 0, filler_count

def analyze_sentiment(text):
    """Analyze sentiment using word lists"""
    words = re.findall(r'\b\w+\b', text.lower())
    
    positive_count = sum(1 for word in words if word in POSITIVE_WORDS)
    negative_count = sum(1 for word in words if word in NEGATIVE_WORDS)
    
    total_sentiment = positive_count + negative_count
    
    if total_sentiment == 0:
        return 0.5, positive_count, negative_count
    
    sentiment_score = positive_count / total_sentiment
    return sentiment_score, positive_count, negative_count

def check_salutation(text):
    """Check for proper greeting and closing"""
    greetings = ['hello', 'hi', 'good morning', 'good afternoon', 'good evening', 
                 'greetings', 'hey there', 'welcome']
    closings = ['thank you', 'thanks', 'regards', 'bye', 'goodbye', 
                'have a great day', 'have a good day', 'take care']
    
    lower_text = text.lower()
    
    has_greeting = any(greeting in lower_text for greeting in greetings)
    has_closing = any(closing in lower_text for closing in closings)
    
    return {
        'has_greeting': has_greeting,
        'has_closing': has_closing,
        'score': (0.5 if has_greeting else 0) + (0.5 if has_closing else 0)
    }

def calculate_semantic_relevance(text, keywords):
    """Calculate keyword-based relevance"""
    lower_text = text.lower()
    keyword_count = sum(1 for keyword in keywords if keyword in lower_text)
    return min(keyword_count / len(keywords), 1)

def calculate_speech_rate(word_count, duration_seconds):
    """Calculate words per minute"""
    return (word_count / duration_seconds) * 60 if duration_seconds > 0 else 0

def score_transcript(text, duration=52):
    """Main scoring function"""
    if not text or not text.strip():
        return None
    
    # Calculate base statistics
    stats = calculate_word_stats(text)
    grammar_score, grammar_errors = calculate_grammar_score(text)
    filler_rate, filler_count = calculate_filler_rate(stats['words'])
    sentiment_score, pos_count, neg_count = analyze_sentiment(text)
    salutation = check_salutation(text)
    speech_rate = calculate_speech_rate(stats['word_count'], duration)
    
    criteria_scores = []
    total_weighted_score = 0
    
    # 1. Content & Relevance
    keyword_relevance = calculate_semantic_relevance(
        text, 
        RUBRIC_CRITERIA["Content & Relevance"]["keywords"]
    )
    length_score = min(stats['word_count'] / RUBRIC_CRITERIA["Content & Relevance"]["min_words"], 1)
    content_score = (keyword_relevance * 0.6 + length_score * 0.4) * 100
    
    criteria_scores.append({
        "name": "Content & Relevance",
        "score": round(content_score),
        "weight": RUBRIC_CRITERIA["Content & Relevance"]["weight"],
        "feedback": f"Keyword match: {keyword_relevance*100:.0f}%, Length adequacy: {length_score*100:.0f}%",
        "details": {
            "keyword_relevance": f"{keyword_relevance*100:.0f}%",
            "length_adequacy": f"{length_score*100:.0f}%"
        }
    })
    total_weighted_score += content_score * RUBRIC_CRITERIA["Content & Relevance"]["weight"]
    
    # 2. Communication Skills
    comm_score = (grammar_score * 0.5 + stats['ttr'] * 0.5) * 100
    
    criteria_scores.append({
        "name": "Communication Skills",
        "score": round(comm_score),
        "weight": RUBRIC_CRITERIA["Communication Skills"]["weight"],
        "feedback": f"Grammar: {grammar_score*100:.0f}% ({grammar_errors} errors), TTR: {stats['ttr']*100:.1f}%",
        "details": {
            "grammar_score": f"{grammar_score*100:.0f}%",
            "grammar_errors": grammar_errors,
            "ttr": f"{stats['ttr']*100:.1f}%"
        }
    })
    total_weighted_score += comm_score * RUBRIC_CRITERIA["Communication Skills"]["weight"]
    
    # 3. Professional Etiquette
    etiquette_score = salutation['score'] * 100
    
    criteria_scores.append({
        "name": "Professional Etiquette",
        "score": round(etiquette_score),
        "weight": RUBRIC_CRITERIA["Professional Etiquette"]["weight"],
        "feedback": f"{'✓' if salutation['has_greeting'] else '✗'} Greeting, {'✓' if salutation['has_closing'] else '✗'} Closing",
        "details": {
            "has_greeting": salutation['has_greeting'],
            "has_closing": salutation['has_closing']
        }
    })
    total_weighted_score += etiquette_score * RUBRIC_CRITERIA["Professional Etiquette"]["weight"]
    
    # 4. Engagement & Tone
    engagement_score = sentiment_score * 100
    
    criteria_scores.append({
        "name": "Engagement & Tone",
        "score": round(engagement_score),
        "weight": RUBRIC_CRITERIA["Engagement & Tone"]["weight"],
        "feedback": f"Sentiment: {sentiment_score*100:.0f}% positive (P:{pos_count}, N:{neg_count})",
        "details": {
            "sentiment_score": f"{sentiment_score*100:.0f}%",
            "positive_words": pos_count,
            "negative_words": neg_count
        }
    })
    total_weighted_score += engagement_score * RUBRIC_CRITERIA["Engagement & Tone"]["weight"]
    
    # 5. Technical Accuracy
    optimal_wpm_range = (120, 180)
    speech_rate_score = 1.0 if optimal_wpm_range[0] <= speech_rate <= optimal_wpm_range[1] else max(0, 1 - abs(speech_rate - 150) / 150)
    filler_score = max(0, 1 - (filler_rate / 0.05))
    technical_score = (speech_rate_score * 0.5 + filler_score * 0.5) * 100
    
    criteria_scores.append({
        "name": "Technical Accuracy",
        "score": round(technical_score),
        "weight": RUBRIC_CRITERIA["Technical Accuracy"]["weight"],
        "feedback": f"Speech rate: {speech_rate:.0f} WPM, Filler words: {filler_rate*100:.1f}% ({filler_count} words)",
        "details": {
            "speech_rate": f"{speech_rate:.0f} WPM",
            "filler_rate": f"{filler_rate*100:.1f}%",
            "filler_count": filler_count
        }
    })
    total_weighted_score += technical_score * RUBRIC_CRITERIA["Technical Accuracy"]["weight"]
    
    return {
        "overall_score": round(total_weighted_score),
        "criteria_scores": criteria_scores,
        "metadata": {
            "word_count": stats['word_count'],
            "unique_words": stats['unique_words'],
            "ttr": f"{stats['ttr']*100:.1f}%",
            "speech_rate": f"{speech_rate:.0f} WPM",
            "duration": duration,
            "grammar_errors": grammar_errors,
            "filler_count": filler_count
        }
    }

def main():
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>🎯 Transcript Scoring System</h1>
        <p>Advanced AI-powered transcript evaluation with multi-dimensional scoring</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        duration = st.number_input("Duration (seconds)", min_value=1, max_value=600, value=52)
        
        st.markdown("---")
        st.header("📚 About")
        st.info("""
        This system evaluates transcripts using:
        - **Rule-Based** scoring (grammar, WPM)
        - **NLP-Based** analysis (sentiment)
        - **Data-Driven** rubric weighting
        """)
        
        st.markdown("---")
        st.header("📊 Scoring Criteria")
        for criterion, config in RUBRIC_CRITERIA.items():
            st.write(f"**{criterion}** ({config['weight']*100:.0f}%)")
            st.caption(config['description'])
    
    # Main content
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("📝 Input Transcript")
        
        # Tab for input methods
        tab1, tab2 = st.tabs(["✍️ Paste Text", "📤 Upload File"])
        
        with tab1:
            transcript = st.text_area(
                "Enter or paste transcript here:",
                height=300,
                placeholder="Example: Hello! Thank you for calling our customer service..."
            )
        
        with tab2:
            uploaded_file = st.file_uploader("Upload a .txt file", type=['txt'])
            if uploaded_file:
                transcript = uploaded_file.read().decode('utf-8')
                st.text_area("Uploaded content:", transcript, height=200, disabled=True)
            else:
                transcript = ""
        
        # Sample transcript button
        if st.button("📋 Load Sample Transcript"):
            transcript = """Hello! Thank you for calling our customer service. My name is Sarah and I'm here to help you today. I understand you're having issues with your recent order. Let me assist you with that right away. I've reviewed your account and I can see the problem. We'll get this resolved for you immediately. I apologize for any inconvenience this may have caused. Is there anything else I can help you with today? Thank you for your patience and have a wonderful day!"""
            st.rerun()
        
        # Analyze button
        if st.button("🚀 Analyze Transcript", type="primary", use_container_width=True):
            if transcript and transcript.strip():
                with st.spinner("Analyzing transcript..."):
                    results = score_transcript(transcript, duration)
                    
                    if results:
                        st.session_state['results'] = results
                        st.session_state['transcript'] = transcript
                        st.success("✅ Analysis complete!")
                    else:
                        st.error("❌ Failed to analyze transcript")
            else:
                st.warning("⚠️ Please enter a transcript first")
    
    with col2:
        st.header("ℹ️ Quick Info")
        st.info("""
        **How to use:**
        1. Paste or upload transcript
        2. Set duration (if known)
        3. Click "Analyze"
        4. Review detailed results
        5. Export as JSON
        """)
    
    # Display results
    if 'results' in st.session_state:
        results = st.session_state['results']
        
        st.markdown("---")
        st.header("📊 Analysis Results")
        
        # Overall Score
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            score = results['overall_score']
            score_class = 'score-green' if score >= 80 else 'score-yellow' if score >= 60 else 'score-red'
            
            st.markdown(f"""
            <div class="metric-card">
                <h2 style="text-align: center; margin-bottom: 0;">Overall Score</h2>
                <div class="score-badge {score_class}">{score}</div>
                <p style="text-align: center; color: #666;">out of 100</p>
            </div>
            """, unsafe_allow_html=True)
        
        # Metadata
        st.subheader("📈 Metadata")
        meta_cols = st.columns(5)
        metadata_items = [
            ("Word Count", results['metadata']['word_count']),
            ("Unique Words", results['metadata']['unique_words']),
            ("TTR", results['metadata']['ttr']),
            ("Speech Rate", results['metadata']['speech_rate']),
            ("Duration", f"{results['metadata']['duration']}s")
        ]
        
        for col, (label, value) in zip(meta_cols, metadata_items):
            col.metric(label, value)
        
        # Detailed Breakdown
        st.subheader("🔍 Detailed Breakdown")
        
        for criterion in results['criteria_scores']:
            with st.expander(f"**{criterion['name']}** - Score: {criterion['score']}/100", expanded=True):
                # Progress bar
                score_color = '#10b981' if criterion['score'] >= 80 else '#f59e0b' if criterion['score'] >= 60 else '#ef4444'
                st.markdown(f"""
                <div style="background: #f3f4f6; border-radius: 10px; height: 30px; position: relative;">
                    <div style="background: {score_color}; width: {criterion['score']}%; height: 100%; border-radius: 10px; 
                                display: flex; align-items: center; justify-content: center; color: white; font-weight: bold;">
                        {criterion['score']}%
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.write(f"**Feedback:** {criterion['feedback']}")
                with col2:
                    st.write(f"**Weight:** {criterion['weight']*100:.0f}%")
        
        # Export
        st.markdown("---")
        col1, col2 = st.columns(2)
        
        with col1:
            json_str = json.dumps(results, indent=2)
            st.download_button(
                label="📥 Download Results (JSON)",
                data=json_str,
                file_name="transcript_score_results.json",
                mime="application/json",
                use_container_width=True
            )
        
        with col2:
            if st.button("🗑️ Clear Results", use_container_width=True):
                del st.session_state['results']
                del st.session_state['transcript']
                st.rerun()

if __name__ == "__main__":
    main()