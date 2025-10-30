"""
Part 1: Data Handling and Preprocessing
Customer Feedback Analysis System

This script performs comprehensive data cleaning and preprocessing:
- Removing duplicates and special characters
- Tokenization, lemmatization, stopword removal
- Handling missing or noisy data
"""

import pandas as pd
import numpy as np
import re
import string
from collections import Counter

try:
    import nltk
    from nltk.corpus import stopwords
    from nltk.tokenize import word_tokenize
    from nltk.stem import WordNetLemmatizer
    NLTK_AVAILABLE = True
except ImportError:
    NLTK_AVAILABLE = False
    print("Warning: NLTK not available. Using basic preprocessing.")

# Download required NLTK data
if NLTK_AVAILABLE:
    try:
        nltk.download('punkt', quiet=True)
        nltk.download('stopwords', quiet=True)
        nltk.download('wordnet', quiet=True)
        nltk.download('omw-1.4', quiet=True)
        nltk.download('punkt_tab', quiet=True)
    except:
        pass


class FeedbackPreprocessor:
    """
    Comprehensive preprocessing pipeline for customer feedback data
    """

    def __init__(self):
        if NLTK_AVAILABLE:
            self.lemmatizer = WordNetLemmatizer()
            self.stop_words = set(stopwords.words('english'))
        else:
            # Basic stopwords if NLTK not available
            self.stop_words = {
                'i', 'me', 'my', 'myself', 'we', 'our', 'ours', 'ourselves',
                'you', 'your', 'yours', 'yourself', 'yourselves', 'he', 'him',
                'his', 'himself', 'she', 'her', 'hers', 'herself', 'it', 'its',
                'itself', 'they', 'them', 'their', 'theirs', 'themselves',
                'what', 'which', 'who', 'whom', 'this', 'that', 'these', 'those',
                'am', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
                'have', 'has', 'had', 'having', 'do', 'does', 'did', 'doing',
                'a', 'an', 'the', 'and', 'but', 'if', 'or', 'because', 'as',
                'until', 'while', 'of', 'at', 'by', 'for', 'with', 'about',
                'against', 'between', 'into', 'through', 'during', 'before',
                'after', 'above', 'below', 'to', 'from', 'up', 'down', 'in',
                'out', 'on', 'off', 'over', 'under', 'again', 'further',
                'then', 'once'
            }

    def load_data(self, filepath):
        """Load customer feedback data"""
        print(f"Loading data from {filepath}...")
        df = pd.read_csv(filepath)
        print(f"Loaded {len(df)} records")
        return df

    def analyze_data_quality(self, df):
        """Analyze data quality issues"""
        print("\n" + "="*80)
        print("DATA QUALITY ANALYSIS")
        print("="*80)

        print(f"\nDataset shape: {df.shape}")
        print(f"\nColumn names: {df.columns.tolist()}")

        # Check for missing values
        print(f"\nMissing values:")
        missing = df.isnull().sum()
        for col, count in missing.items():
            if count > 0:
                print(f"  {col}: {count} ({count/len(df)*100:.2f}%)")

        # Check for empty strings
        print(f"\nEmpty string values:")
        for col in df.columns:
            if df[col].dtype == 'object':
                empty_count = (df[col] == '').sum()
                if empty_count > 0:
                    print(f"  {col}: {empty_count} ({empty_count/len(df)*100:.2f}%)")

        # Check for duplicates
        duplicates = df.duplicated().sum()
        print(f"\nDuplicate records: {duplicates} ({duplicates/len(df)*100:.2f}%)")

        # Value distributions
        if 'sentiment' in df.columns:
            print(f"\nSentiment distribution:")
            print(df['sentiment'].value_counts())

        if 'source' in df.columns:
            print(f"\nSource distribution:")
            print(df['source'].value_counts())

        return df

    def remove_duplicates(self, df):
        """Remove duplicate records"""
        print("\n" + "="*80)
        print("REMOVING DUPLICATES")
        print("="*80)

        initial_count = len(df)
        df = df.drop_duplicates()
        removed = initial_count - len(df)

        print(f"Removed {removed} duplicate records")
        print(f"Remaining records: {len(df)}")

        return df

    def handle_missing_values(self, df):
        """Handle missing and empty values"""
        print("\n" + "="*80)
        print("HANDLING MISSING VALUES")
        print("="*80)

        # Handle missing satisfaction scores
        if 'satisfaction_score' in df.columns:
            # Convert empty strings to NaN
            df['satisfaction_score'] = df['satisfaction_score'].replace('', np.nan)

            # Convert to numeric
            df['satisfaction_score'] = pd.to_numeric(df['satisfaction_score'], errors='coerce')

            missing_scores = df['satisfaction_score'].isnull().sum()
            print(f"\nMissing satisfaction scores: {missing_scores}")

            if missing_scores > 0:
                # Impute based on sentiment
                if 'sentiment' in df.columns:
                    print("Imputing scores based on sentiment...")
                    for sentiment in ['Positive', 'Negative', 'Neutral']:
                        mask = (df['sentiment'] == sentiment) & (df['satisfaction_score'].isnull())
                        if sentiment == 'Positive':
                            df.loc[mask, 'satisfaction_score'] = df[df['sentiment'] == sentiment]['satisfaction_score'].median()
                            if pd.isna(df.loc[mask, 'satisfaction_score'].iloc[0]) if len(df.loc[mask]) > 0 else True:
                                df.loc[mask, 'satisfaction_score'] = 9  # Default for positive
                        elif sentiment == 'Negative':
                            df.loc[mask, 'satisfaction_score'] = df[df['sentiment'] == sentiment]['satisfaction_score'].median()
                            if pd.isna(df.loc[mask, 'satisfaction_score'].iloc[0]) if len(df.loc[mask]) > 0 else True:
                                df.loc[mask, 'satisfaction_score'] = 3  # Default for negative
                        else:
                            df.loc[mask, 'satisfaction_score'] = df[df['sentiment'] == sentiment]['satisfaction_score'].median()
                            if pd.isna(df.loc[mask, 'satisfaction_score'].iloc[0]) if len(df.loc[mask]) > 0 else True:
                                df.loc[mask, 'satisfaction_score'] = 6  # Default for neutral

        # Handle missing sentiments
        if 'sentiment' in df.columns:
            missing_sentiment = (df['sentiment'] == '') | (df['sentiment'].isnull())
            missing_count = missing_sentiment.sum()

            if missing_count > 0:
                print(f"\nMissing sentiments: {missing_count}")
                print("Imputing sentiments based on satisfaction scores...")

                # Impute based on satisfaction score
                mask_high = missing_sentiment & (df['satisfaction_score'] >= 7)
                mask_low = missing_sentiment & (df['satisfaction_score'] <= 4)
                mask_mid = missing_sentiment & (df['satisfaction_score'] > 4) & (df['satisfaction_score'] < 7)

                df.loc[mask_high, 'sentiment'] = 'Positive'
                df.loc[mask_low, 'sentiment'] = 'Negative'
                df.loc[mask_mid, 'sentiment'] = 'Neutral'

                # If still missing, use Neutral as default
                df['sentiment'] = df['sentiment'].replace('', 'Neutral')

        # Handle missing feedback text (should be rare but critical)
        if 'feedback_text' in df.columns:
            missing_text = df['feedback_text'].isnull() | (df['feedback_text'] == '')
            if missing_text.sum() > 0:
                print(f"\nRemoving {missing_text.sum()} records with missing feedback text")
                df = df[~missing_text]

        return df

    def clean_text(self, text):
        """Clean individual text: remove special characters, extra spaces"""
        if not isinstance(text, str):
            return ""

        # Convert to lowercase
        text = text.lower()

        # Remove URLs
        text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)

        # Remove email addresses
        text = re.sub(r'\S+@\S+', '', text)

        # Remove mentions and hashtags (for social media)
        text = re.sub(r'@\w+', '', text)
        text = re.sub(r'#\w+', '', text)

        # Remove extra punctuation but keep sentence structure
        text = re.sub(r'\.{2,}', '.', text)  # Multiple periods to single
        text = re.sub(r'!{2,}', '!', text)   # Multiple exclamation to single
        text = re.sub(r'\?{2,}', '?', text)  # Multiple question marks to single

        # Remove extra whitespaces
        text = re.sub(r'\s+', ' ', text).strip()

        return text

    def tokenize_text(self, text):
        """Tokenize text into words"""
        if NLTK_AVAILABLE:
            try:
                tokens = word_tokenize(text)
            except:
                # Fallback to simple split
                tokens = text.split()
        else:
            # Simple tokenization
            # Remove punctuation first
            text = text.translate(str.maketrans('', '', string.punctuation))
            tokens = text.split()

        return tokens

    def remove_stopwords_and_lemmatize(self, tokens):
        """Remove stopwords and lemmatize tokens"""
        # Remove stopwords
        tokens = [word for word in tokens if word.lower() not in self.stop_words]

        # Remove very short words (likely not meaningful)
        tokens = [word for word in tokens if len(word) > 2]

        # Lemmatize if NLTK available
        if NLTK_AVAILABLE:
            try:
                tokens = [self.lemmatizer.lemmatize(word) for word in tokens]
            except:
                pass

        return tokens

    def preprocess_text_column(self, df):
        """Apply full preprocessing pipeline to feedback text"""
        print("\n" + "="*80)
        print("TEXT PREPROCESSING")
        print("="*80)

        # Clean text
        print("\n1. Cleaning text (removing special characters, URLs, etc.)...")
        df['cleaned_text'] = df['feedback_text'].apply(self.clean_text)

        # Tokenize
        print("2. Tokenizing text...")
        df['tokens'] = df['cleaned_text'].apply(self.tokenize_text)

        # Remove stopwords and lemmatize
        print("3. Removing stopwords and lemmatizing...")
        df['processed_tokens'] = df['tokens'].apply(self.remove_stopwords_and_lemmatize)

        # Create processed text (rejoined tokens)
        df['processed_text'] = df['processed_tokens'].apply(lambda x: ' '.join(x))

        # Calculate text statistics
        df['text_length'] = df['feedback_text'].apply(len)
        df['word_count'] = df['tokens'].apply(len)
        df['processed_word_count'] = df['processed_tokens'].apply(len)

        print(f"\nText statistics:")
        print(f"  Average original text length: {df['text_length'].mean():.2f} characters")
        print(f"  Average word count: {df['word_count'].mean():.2f} words")
        print(f"  Average processed word count: {df['processed_word_count'].mean():.2f} words")

        return df

    def generate_report(self, df, output_path):
        """Generate preprocessing report"""
        print("\n" + "="*80)
        print("GENERATING PREPROCESSING REPORT")
        print("="*80)

        report = []
        report.append("="*80)
        report.append("DATA PREPROCESSING REPORT")
        report.append("Customer Feedback Analysis System")
        report.append("="*80)
        report.append("")
        report.append(f"Date: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")
        report.append("DATASET SUMMARY")
        report.append("-"*80)
        report.append(f"Total records after preprocessing: {len(df)}")
        report.append(f"Total columns: {len(df.columns)}")
        report.append("")
        report.append("COLUMNS:")
        for col in df.columns:
            report.append(f"  - {col}")
        report.append("")
        report.append("SENTIMENT DISTRIBUTION:")
        for sentiment, count in df['sentiment'].value_counts().items():
            report.append(f"  {sentiment}: {count} ({count/len(df)*100:.2f}%)")
        report.append("")
        report.append("SOURCE DISTRIBUTION:")
        for source, count in df['source'].value_counts().items():
            report.append(f"  {source}: {count} ({count/len(df)*100:.2f}%)")
        report.append("")
        report.append("TEXT STATISTICS:")
        report.append(f"  Average text length: {df['text_length'].mean():.2f} characters")
        report.append(f"  Average word count: {df['word_count'].mean():.2f} words")
        report.append(f"  Average processed word count: {df['processed_word_count'].mean():.2f} words")
        report.append("")
        report.append("SATISFACTION SCORE STATISTICS:")
        report.append(f"  Mean: {df['satisfaction_score'].mean():.2f}")
        report.append(f"  Median: {df['satisfaction_score'].median():.2f}")
        report.append(f"  Std Dev: {df['satisfaction_score'].std():.2f}")
        report.append("")

        # Most common words
        all_tokens = []
        for tokens in df['processed_tokens']:
            all_tokens.extend(tokens)

        word_freq = Counter(all_tokens)
        report.append("TOP 20 MOST COMMON WORDS (after preprocessing):")
        for word, count in word_freq.most_common(20):
            report.append(f"  {word}: {count}")

        report.append("")
        report.append("="*80)

        report_text = '\n'.join(report)

        # Save report
        with open(output_path, 'w') as f:
            f.write(report_text)

        print(f"\n✓ Report saved to {output_path}")
        print("\n" + report_text)

        return report_text

    def save_cleaned_data(self, df, output_path):
        """Save cleaned and preprocessed data"""
        print(f"\nSaving cleaned data to {output_path}...")

        # Select relevant columns for output
        output_cols = [
            'feedback_id', 'timestamp', 'source', 'feedback_text',
            'cleaned_text', 'processed_text', 'sentiment',
            'satisfaction_score', 'customer_id', 'product_category',
            'text_length', 'word_count', 'processed_word_count'
        ]

        # Only include columns that exist
        output_cols = [col for col in output_cols if col in df.columns]

        df_output = df[output_cols].copy()
        df_output.to_csv(output_path, index=False)

        print(f"✓ Cleaned data saved ({len(df_output)} records)")

        return df_output


def main():
    """Main preprocessing pipeline"""
    print("\n" + "="*80)
    print("CUSTOMER FEEDBACK DATA PREPROCESSING PIPELINE")
    print("="*80)

    # Initialize preprocessor
    preprocessor = FeedbackPreprocessor()

    # Load data
    df = preprocessor.load_data('data/raw_customer_feedback.csv')

    # Analyze data quality
    df = preprocessor.analyze_data_quality(df)

    # Remove duplicates
    df = preprocessor.remove_duplicates(df)

    # Handle missing values
    df = preprocessor.handle_missing_values(df)

    # Preprocess text
    df = preprocessor.preprocess_text_column(df)

    # Generate report
    preprocessor.generate_report(df, 'data/preprocessing_report.txt')

    # Save cleaned data
    preprocessor.save_cleaned_data(df, 'data/cleaned_customer_feedback.csv')

    print("\n" + "="*80)
    print("PREPROCESSING COMPLETE!")
    print("="*80)
    print("\nOutput files:")
    print("  - data/cleaned_customer_feedback.csv")
    print("  - data/preprocessing_report.txt")

    return df


if __name__ == "__main__":
    df = main()
