# Product Discovery Assistant

**Group 159 \| Conversational AI \| BITS Pilani WILP**

## 1. Project Overview

The Product Discovery Assistant is a conversational application that
helps users discover products from a predefined product catalogue using
natural-language queries.

Users can describe the product they are looking for, specify their
budget and preferred features, and refine their requirements across
multiple conversation turns. The assistant identifies relevant
requirements, retrieves matching products, ranks them using semantic
similarity, and allows users to save selected products to a shortlist
after confirmation.

The application currently supports laptops, smartphones, headphones,
tablets and smartwatches.

## 2. Key Features

-   **Natural-language requirement extraction:** Identifies product
    categories, budget, RAM, storage, features and intended use from
    user messages.
-   **Multi-turn conversations:** Retains previously provided
    requirements during the conversation.
-   **Requirement validation:** Identifies invalid values and
    unsupported requirements.
-   **Requirement correction:** Allows users to modify existing
    constraints and retrieve updated results.
-   **Product filtering:** Filters products using category, budget and
    supported specifications.
-   **Semantic ranking:** Uses sentence embeddings to rank relevant
    products based on the user's query.
-   **Product selection:** Allows users to select a product by its name
    or position in the results.
-   **Confirmation-based shortlist:** Requests user confirmation before
    adding a product to the shortlist.
-   **Duplicate prevention:** Prevents the same product from being added
    to the shortlist more than once.
-   **No-match handling:** Informs users when no products satisfy the
    specified constraints.

## 3. Technology Stack

  Component                     Technology
  ----------------------------- ---------------------------------------------
  Programming language          Python
  User interface                Streamlit
  Natural-language processing   Python regex and rule-based extraction
  Embedding model               Sentence Transformers -- `all-MiniLM-L6-v2`
  Semantic similarity           Cosine similarity
  Product catalogue             JSON
  Shortlist storage             Local JSON file
  Development environment       Visual Studio Code

## 4. Project Architecture

The application follows a modular architecture.

1.  **Streamlit Interface (`app.py`):** Accepts user messages and
    displays assistant responses, product recommendations and shortlist
    information.
2.  **Assistant Controller (`assistant.py`):** Coordinates requirement
    extraction, validation, conversation management, product search,
    product selection and shortlist operations.
3.  **NLP Module (`nlp.py`):** Extracts product requirements from
    natural-language messages.
4.  **Conversation Module (`conversation.py`):** Maintains conversation
    state and updates requirements across turns.
5.  **Validation Module (`validator.py`):** Checks extracted
    requirements for validity.
6.  **Product Search Module (`product_search.py`):** Retrieves products
    satisfying the specified constraints.
7.  **Embedding Module (`embeddings.py`):** Generates embeddings and
    ranks products using semantic similarity.
8.  **Shortlist Module (`shortlist.py`):** Handles shortlist operations
    and duplicate prevention.

## 5. Repository Structure

``` text
conversational-ai-product-discovery/
│
├── data/
│   ├── products.json
│   └── shortlist.json
│
├── src/
│   ├── app.py
│   ├── assistant.py
│   ├── nlp.py
│   ├── conversation.py
│   ├── validator.py
│   ├── product_search.py
│   ├── embeddings.py
│   └── shortlist.py
│
├── tests/
├── documentation/
├── screenshots/
│
├── README.md
├── requirements.txt
└── .gitignore
```

## 6. Installation and Setup

### Prerequisites

-   Python installed on the system.
-   Git.
-   Internet connection for installing dependencies and downloading the
    embedding model when required.

### Step 1: Clone the Repository

``` bash
git clone https://github.com/sweety-garai14/conversational-ai-product-discovery.git
```

### Step 2: Navigate to the Project Directory

``` bash
cd conversational-ai-product-discovery
```

### Step 3: Create a Virtual Environment

**Windows PowerShell:**

``` powershell
python -m venv venv
```

Activate the environment:

``` powershell
.\venv\Scripts\Activate.ps1
```

### Step 4: Install Dependencies

``` bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 7. Running the Application

From the project root directory, execute:

``` bash
python -m streamlit run src/app.py
```

Streamlit will start the application and display a local URL in the
terminal. Open that URL in a web browser to interact with the Product
Discovery Assistant.

## 8. Example Conversations

### Example 1: Product Search

**User:**

> Find me a laptop under ₹65,000 with 16GB RAM and 512GB storage for
> programming.

**Assistant:**

Retrieves and ranks products that satisfy the specified requirements.

### Example 2: Multi-Turn Requirement Collection

**User:**

> I want a smartphone with a good camera.

**Assistant:**

Displays matching products based on the available requirements.

### Example 3: Requirement Correction

**User:**

> I need a laptop under ₹50,000 with 16GB RAM.

**Assistant:**

Searches using the provided constraints.

**User:**

> Increase my budget to ₹80,000.

**Assistant:**

Updates the budget and performs the search again while retaining the
other requirements.

### Example 4: Product Shortlisting

**User:**

> I want the first one.

**Assistant:**

Identifies the selected product.

**User:**

> Add it to my shortlist.

**Assistant:**

Requests confirmation before performing the shortlist operation.

**User:**

> Yes.

**Assistant:**

Adds the product to the shortlist and displays the result.

## 9. Data Storage

### Product Catalogue

The application uses a predefined synthetic product catalogue stored in:

``` text
data/products.json
```

The catalogue contains product information such as product ID, name,
category, brand, price, description and specifications.

It does not retrieve live product prices or availability from external
shopping websites.

### Shortlist

Shortlisted products are stored locally in:

``` text
data/shortlist.json
```

The shortlist persists across application sessions on the same local
project installation.

To reset the shortlist, stop the application and replace the contents of
`shortlist.json` with:

``` json
[]
```

## 10. Testing

The application was evaluated through functional and conversational test
scenarios, including:

-   Multiple requirement extraction from a single message.
-   Missing information handling.
-   Requirement correction and context retention.
-   Product retrieval using multiple constraints.
-   Handling searches with no matching products.
-   Product selection and confirmation-based shortlisting.
-   Duplicate shortlist prevention.
-   Invalid budget handling.
-   Handling requests to shortlist unidentified products.

Screenshots and test execution results are documented in the project
report.

## 11. Current Limitations

-   Product information is restricted to the predefined synthetic
    catalogue.
-   Prices and specifications do not represent live market data.
-   Semantic ranking depends on the selected embedding model.
-   Shortlist data is stored locally in JSON.
-   The application has not been evaluated under large-scale concurrent
    usage.

## 12. Future Enhancements

Potential extensions include:

-   Product comparison based on selected specifications.
-   Product filtering by brand and additional features.
-   Price-range and specification-based sorting.
-   Saving multiple products into named comparison lists.
-   Integration with authorized live product catalogues.

## 13. Project Information

  Field         Details
  ------------- -------------------------------------------------
  Project       Product Discovery Assistant
  Group         159
  Course        Conversational AI
  Institution   BITS Pilani -- Work Integrated Learning Program
  Phase         Phase I -- Core Implementation

## 14. Repository

**GitHub:**\
https://github.com/sweety-garai14/conversational-ai-product-discovery
