import json
import re
from pathlib import Path



FAQ_FILE = Path(__file__).with_name("sample_faq.json")

DEFAULT_DATA = {
    "greetings": ["hello", "hi", "hey", "good morning", "good afternoon"],
    "faqs": [
        {
            "question": "What are your hours of operation?",
            "answer": "We operate Monday through Friday from 9:00 AM to 6:00 PM IST.",
        },
        {
            "question": "How do I submit my internship project?",
            "answer": "You can submit your public GitHub repository link through your Student Workspace.",
        },
        {
            "question": "When will I receive my certificate?",
            "answer": "Certificates are reviewed and issued within 3-5 business days after your code review.",
        },
    ],
}


INTENT_RULES = [
    {
        "name": "business hours",
        "faq_question_pattern": re.compile(r"\bhours?\b", re.IGNORECASE),
        "query_patterns": [
            re.compile(
                r"\b(?:business|working|operating|opening|closing)\s+hours?\b"
                r"|\bhours?\s+of\s+operation\b"
                r"|\bwhen\s+(?:do|are)\s+you\s+(?:open|close)\b"
                r"|\bwhat\s+time\s+(?:do|are)\s+you\s+(?:open|close)\b"
                r"|\b(?:are\s+you|is\s+the\s+office)\s+open\b"
                r"|\bopening\s+and\s+closing\s+times?\b"
                r"|\b(?:your|our|the)\s+(?:business\s+)?hours?\b"
                r"|\bhours?\s*[?.!]*$"
                r"|\bwhat\s+days?\s+(?:are|do)\s+you\s+(?:open|operate)\b",
                re.IGNORECASE,
            )
        ],
    },
    {
        "name": "internship project submission",
        "faq_question_pattern": re.compile(r"\binternship\s+project\b", re.IGNORECASE),
        "query_patterns": [
            re.compile(r"\b(?:submit|submission|upload|turn\s+in|send)\b", re.IGNORECASE),
            re.compile(
                r"\b(?:internship|project|github|repository|repo|student\s+workspace)\b",
                re.IGNORECASE,
            ),
        ],
    },
    {
        "name": "certificate",
        "faq_question_pattern": re.compile(r"\bcertificates?\b", re.IGNORECASE),
        "query_patterns": [
            re.compile(r"\b(?:certificate|certification)\b", re.IGNORECASE)
        ],
    },
]

EXIT_PATTERN = re.compile(
    r"^(?:bye|goodbye|exit|quit)[.!]*$",
    re.IGNORECASE
)


def normalize_text(text):
    """Convert input to lowercase and remove extra whitespace."""
    return re.sub(r"\s+", " ", text.strip().lower())


def load_dataset():
    """Load and validate the JSON FAQ file or use built-in data."""

    try:
        data = json.loads(FAQ_FILE.read_text(encoding="utf-8"))

        if not isinstance(data, dict):
            raise ValueError("The JSON root must be an object.")

        greetings = data.get("greetings", DEFAULT_DATA["greetings"])
        faqs = data.get("faqs", DEFAULT_DATA["faqs"])

        if not isinstance(greetings, list):
            greetings = DEFAULT_DATA["greetings"]

        if not isinstance(faqs, list):
            faqs = DEFAULT_DATA["faqs"]

        
        valid_faqs = [
            item
            for item in faqs
            if isinstance(item, dict)
            and isinstance(item.get("question"), str)
            and item["question"].strip()
            and isinstance(item.get("answer"), str)
            and item["answer"].strip()
        ]

        if not valid_faqs:
            valid_faqs = DEFAULT_DATA["faqs"].copy()

        valid_greetings = [
            greeting.strip().lower()
            for greeting in greetings
            if isinstance(greeting, str) and greeting.strip()
        ]

        if not valid_greetings:
            valid_greetings = DEFAULT_DATA["greetings"].copy()

        print(f"Loaded {len(valid_faqs)} FAQs from {FAQ_FILE.name}.")

        return {
            "greetings": valid_greetings,
            "faqs": valid_faqs
        }

    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as error:
        print(f"Could not load {FAQ_FILE.name}: {error}")
        print("Using the built-in sample FAQ data instead.\n")

        return {
            "greetings": DEFAULT_DATA["greetings"].copy(),
            "faqs": DEFAULT_DATA["faqs"].copy()
        }


def build_greeting_pattern(greetings):
    """Create a regex pattern to recognize greetings."""

    if not greetings:
        return None

    alternatives = "|".join(
        re.escape(greeting)
        for greeting in sorted(greetings, key=len, reverse=True)
    )

    return re.compile(
        rf"^\s*(?:{alternatives})(?=\b|[!,.?])",
        re.IGNORECASE
    )


def is_greeting_only(message, greeting_pattern):
    """Check whether the user's message contains only a greeting."""

    if greeting_pattern is None:
        return False

    match = greeting_pattern.match(message)

    if not match:
        return False

    remaining_text = message[match.end():].strip(" \t\n!,.?")

    return not remaining_text


def find_faq_for_intent(faqs, question_pattern):
    """Find the FAQ associated with a detected intent."""

    for faq in faqs:
        if question_pattern.search(normalize_text(faq["question"])):
            return faq

    return None


def match_faqs(message, faqs):
    """Identify all matching FAQs and support multiple intents."""

    matched_faqs = []

    for rule in INTENT_RULES:

        patterns_match = all(
            pattern.search(message)
            for pattern in rule["query_patterns"]
        )

        if patterns_match:

            faq = find_faq_for_intent(
                faqs,
                rule["faq_question_pattern"]
            )

            if faq and faq not in matched_faqs:
                matched_faqs.append(faq)

    return matched_faqs


def display_faq_answers(matched_faqs):
    """Display answers for one or multiple detected intents."""

    if len(matched_faqs) == 1:

        faq = matched_faqs[0]

        print(f"\nBot: {faq['answer']}")
        return

    print(f"\nBot: I found {len(matched_faqs)} answers for your questions:")

    for number, faq in enumerate(matched_faqs, start=1):

        print(f"\n{number}. {faq['question']}")
        print(f"   {faq['answer']}")


def display_fallback(faqs):
    """Handle queries that the chatbot does not recognize."""

    print("\nBot: Sorry, I couldn't understand that question.")
    print("You can ask me about:")

    for faq in faqs:
        print(f"  - {faq['question']}")

    print("Please try asking in a different way.")


def get_user_input():
    """Safely read the user's input."""

    try:
        return input("\nYou: ").strip()

    except (EOFError, KeyboardInterrupt):
        print("\n\nBot: Chat ended. Goodbye!")
        return None


def main():
    """Run the chatbot conversation."""

    dataset = load_dataset()

    greetings = dataset["greetings"]
    faqs = dataset["faqs"]

    greeting_pattern = build_greeting_pattern(greetings)

    

    state = "greeting"

    while state != "exit":

        if state == "greeting":

            print("=" * 55)
            print("          WELCOME TO THE STUDENT SUPPORT BOT")
            print("=" * 55)

            print("Bot: Hello! How can I help you today?")
            print("You can ask about business hours, project submission, or certificates.")
            print("Type 'bye', 'exit', or 'quit' whenever you want to leave.")

            state = "listening"
            continue

        user_input = get_user_input()

        if user_input is None:
            break

        if not user_input:
            print("Bot: Please enter a question so I can help you.")
            continue

        message = normalize_text(user_input)

        
        if EXIT_PATTERN.fullmatch(message):

            print("\nBot: Thank you for contacting us. Goodbye!")

            state = "exit"
            continue

        
        state = "identifying"

        greeting_detected = bool(
            greeting_pattern and greeting_pattern.match(message)
        )

        greeting_only = is_greeting_only(
            message,
            greeting_pattern
        )

        matched_faqs = match_faqs(message, faqs)

        
        state = "resolving"

        if greeting_detected:
            print("Bot: Hello! ", end="")

        if matched_faqs:

            display_faq_answers(matched_faqs)

        elif greeting_only:

            print(
                "Welcome! You can ask me about our hours, "
                "project submission, or certificates."
            )

        else:

            display_fallback(faqs)

        state = "listening"

    print("\nChatbot session closed.")


if __name__ == "__main__":
    main()
