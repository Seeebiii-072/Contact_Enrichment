import os
import sys
import time
import json
import argparse
import requests
import pandas as pd

from dotenv import load_dotenv

# Fix Windows console encoding for Japanese/Chinese/Unicode text
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(
            encoding="utf-8",
            errors="replace"
        )
        sys.stderr.reconfigure(
            encoding="utf-8",
            errors="replace"
        )
    except Exception:
        pass
# ============================================================
# ENVIRONMENT
# ============================================================

load_dotenv()


# ============================================================
# CONFIGURATION
# ============================================================

SERPER_API_KEY = os.getenv("SERPER_API_KEY")

APIFY_API_TOKEN = os.getenv("APIFY_API_TOKEN")

APIFY_ACTOR_ID = os.getenv(
    "APIFY_ACTOR_ID",
    "anchor~linkedin-profile-enrichment"
)

OPENROUTER_API_KEY = os.getenv(
    "OPENROUTER_API_KEY"
)

OPENROUTER_MODEL = os.getenv(
    "OPENROUTER_MODEL",
    "google/gemini-2.5-flash"
)


SERPER_URL = "https://google.serper.dev/search"

OPENROUTER_URL = (
    "https://openrouter.ai/api/v1/chat/completions"
)


SERPER_HEADERS = {
    "X-API-KEY": SERPER_API_KEY,
    "Content-Type": "application/json"
}


# ============================================================
# VALID DEPARTMENT BUCKETS
# ============================================================

VALID_BUCKETS = {
    "Clerk's Office",
    "Zoning and Planning",
    "Accounting",
    "Public Works",
    "Human Resources",
    "Public Records",
    "IT",
    "Forms"
}


# ============================================================
# VALID SUB FUNCTIONS
# ============================================================

VALID_SUBFUNCTIONS = {

    "Clerk's Office": {
        "Meeting Packets",
        "Ordinance Approval",
        "Minutes Archive",
        "Public Records Requests"
    },

    "Zoning and Planning": {
        "Permit Applications",
        "Site Plans",
        "Review Routing",
        "GIS Lookup",
        "Planning Commission Approval"
    },

    "Accounting": {
        "AP Invoice Processing",
        "Purchasing",
        "Contract Routing"
    },

    "Public Works": {
        "Work Orders",
        "Capital Projects",
        "Asset Documentation",
        "Fleet Maintenance",
        "Road Projects"
    },

    "Human Resources": {
        "Personnel Files",
        "Hiring",
        "Onboarding",
        "Performance Reviews"
    },

    "Public Records": {
        "FOIA",
        "Open Records",
        "Automated Routing",
        "Deadline Tracking",
        "Redaction Workflow"
    },

    "IT": {
        "Help Desk Requests",
        "Change Management",
        "Asset Documentation",
        "SOP Library"
    },

    "Forms": {
        "Permit Request",
        "Vacation Request",
        "Citizen Complaint",
        "Purchase Request",
        "Public Records Request"
    }
}


# ============================================================
# SERPER SEARCH
# ============================================================

def search_serper(query):

    if not SERPER_API_KEY:
        print("ERROR: SERPER_API_KEY missing")
        return None

    payload = {
        "q": query,
        "num": 10
    }

    try:

        response = requests.post(
            SERPER_URL,
            headers=SERPER_HEADERS,
            json=payload,
            timeout=30
        )

        response.raise_for_status()

        return response.json()

    except Exception as e:

        print("Search Error:", e)

        return None


# ============================================================
# FIND LINKEDIN
# ============================================================

def find_linkedin(result):

    if not result:
        return ""

    organic = result.get(
        "organic",
        []
    )

    for item in organic:

        link = item.get(
            "link",
            ""
        )

        if "linkedin.com/in/" in link.lower():

            return link

    return ""


# ============================================================
# BUILD SEARCH QUERIES
# ============================================================

def build_query(
    name,
    company,
    email
):

    queries = []

    if name and company:

        queries.append(
            f'site:linkedin.com/in "{name}" "{company}"'
        )

    if name:

        queries.append(
            f'{name} LinkedIn'
        )

    if email:

        queries.append(
            f'"{email}"'
        )

    return queries


# ============================================================
# APIFY - NEW ACTOR
# ============================================================

def scrape_linkedin_with_apify(
    linkedin_url,
    record_id
):

    if not linkedin_url:

        return None

    if not APIFY_API_TOKEN:

        print(
            "ERROR: APIFY_API_TOKEN missing"
        )

        return None


    # --------------------------------------------------------
    # NEW ACTOR INPUT
    # --------------------------------------------------------

    payload = {

        "findContacts": False,

        "scrapeCompany": False,

        "urls": [

            {
                "url": linkedin_url
            }

        ]

    }


    apify_url = (
        f"https://api.apify.com/v2/acts/"
        f"{APIFY_ACTOR_ID}/"
        f"run-sync-get-dataset-items"
    )


    params = {

        "token": APIFY_API_TOKEN
    }


    try:

        print(
            "Sending LinkedIn URL to Apify..."
        )

        response = requests.post(

            apify_url,

            params=params,

            json=payload,

            timeout=180

        )


        response.raise_for_status()


        data = response.json()


        print(
            "Apify profile fetched"
        )


        # ----------------------------------------------------
        # ACTOR RETURNS LIST
        # ----------------------------------------------------

        if isinstance(data, list):

            if not data:

                return None

            return data[0]


        # ----------------------------------------------------
        # ACTOR RETURNS OBJECT
        # ----------------------------------------------------

        if isinstance(data, dict):

            return data


        return None


    except requests.exceptions.RequestException as e:

        print(
            "Apify Request Error:",
            e
        )

        return None


    except Exception as e:

        print(
            "Apify Error:",
            e
        )

        return None


# ============================================================
# SAFE STRING
# ============================================================

def clean_value(value):

    if value is None:
        return ""

    if isinstance(value, str):

        return value.strip()

    return str(value).strip()


# ============================================================
# EXTRACT APIFY PROFILE
#
# SUPPORTS NEW ACTOR FORMAT
# ============================================================

def extract_profile_data(raw_profile):

    if not raw_profile:

        return {}


    # --------------------------------------------------------
    # IF LIST
    # --------------------------------------------------------

    if isinstance(raw_profile, list):

        if not raw_profile:

            return {}

        raw_profile = raw_profile[0]


    if not isinstance(
        raw_profile,
        dict
    ):

        return {}


    # ========================================================
    # NAME
    # ========================================================

    first_name = clean_value(
        raw_profile.get(
            "firstName"
        )
    )

    last_name = clean_value(
        raw_profile.get(
            "lastName"
        )
    )


    full_name = " ".join(

        x for x in [

            first_name,
            last_name

        ]

        if x

    ).strip()


    if not full_name:

        full_name = clean_value(
            raw_profile.get(
                "name"
            )
        )


    # ========================================================
    # TITLE
    # ========================================================

    title = clean_value(

        raw_profile.get(
            "jobTitle"
        )

        or raw_profile.get(
            "headline"
        )

    )


    headline = clean_value(

        raw_profile.get(
            "headline"
        )

    )


    # ========================================================
    # LOCATION
    # ========================================================

    location = clean_value(

        raw_profile.get(
            "geoLocationName"
        )

    )


    city = ""


    if location:

        parts = [

            x.strip()

            for x in location.split(",")

            if x.strip()

        ]


        if len(parts) >= 2:

            city = parts[0]

        elif len(parts) == 1:

            city = parts[0]


    # ========================================================
    # COUNTRY
    # ========================================================

    country = clean_value(

        raw_profile.get(
            "geoCountryName"
        )

    )


    country_code = clean_value(

        raw_profile.get(
            "countryCode"
        )

    )


    # ========================================================
    # ORGANIZATION
    # ========================================================

    organization = clean_value(

        raw_profile.get(
            "companyName"
        )

        or raw_profile.get(
            "currentCompany",
            {}
        ).get(
            "name"
        )
        if isinstance(
            raw_profile.get(
                "currentCompany",
                {}
            ),
            dict
        )
        else ""

    )


    # ========================================================
    # LINKEDIN URL
    # ========================================================

    linkedin_url = clean_value(

        raw_profile.get(
            "inputUrl"
        )

        or raw_profile.get(
            "url"
        )

    )


    # ========================================================
    # PUBLIC IDENTIFIER
    # ========================================================

    public_identifier = clean_value(

        raw_profile.get(
            "publicIdentifier"
        )

    )


    # ========================================================
    # EXPERIENCE
    # ========================================================

    positions = raw_profile.get(
        "positions",
        []
    )


    experience_lines = []


    if isinstance(
        positions,
        list
    ):

        for position in positions:

            if not isinstance(
                position,
                dict
            ):

                continue


            position_title = clean_value(

                position.get(
                    "title"
                )

            )


            position_location = clean_value(

                position.get(
                    "locationName"
                )

            )


            description = clean_value(

                position.get(
                    "description"
                )

            )


            company_data = position.get(
                "company",
                {}
            )


            company_name = ""


            if isinstance(
                company_data,
                dict
            ):

                company_name = clean_value(

                    company_data.get(
                        "name"
                    )

                )


            parts = []


            if position_title:

                parts.append(
                    position_title
                )


            if company_name:

                parts.append(
                    company_name
                )


            if position_location:

                parts.append(
                    position_location
                )


            line = " | ".join(
                parts
            )


            if description:

                line += (
                    "\n"
                    + description
                )


            if line:

                experience_lines.append(
                    line
                )


    experience_text = "\n\n".join(
        experience_lines
    )


    # ========================================================
    # EDUCATION
    # ========================================================

    education = raw_profile.get(
        "educations",
        []
    )


    education_text = []


    if isinstance(
        education,
        list
    ):

        for edu in education:

            if not isinstance(
                edu,
                dict
            ):

                continue


            school = clean_value(

                edu.get(
                    "schoolName"
                )
                or edu.get(
                    "school"
                )

            )


            degree = clean_value(

                edu.get(
                    "degreeName"
                )
                or edu.get(
                    "degree"
                )

            )


            if school and degree:

                education_text.append(
                    f"{degree} | {school}"
                )

            elif school:

                education_text.append(
                    school
                )

            elif degree:

                education_text.append(
                    degree
                )


    education_text = "\n".join(
        education_text
    )


    # ========================================================
    # SKILLS
    # ========================================================

    skills = raw_profile.get(
        "skills",
        []
    )


    if isinstance(
        skills,
        list
    ):

        skills_text = ", ".join(

            clean_value(skill)

            for skill in skills

            if clean_value(skill)

        )

    else:

        skills_text = clean_value(
            skills
        )


    # ========================================================
    # RETURN NORMALIZED PROFILE
    # ========================================================

    return {

        "Full Name":
            full_name,

        "Title":
            title,

        "Headline":
            headline,

        "City":
            city,

        "Location":
            location,

        "Country":
            country,

        "Country Code":
            country_code,

        "Organization":
            organization,

        "LinkedIn URL":
            linkedin_url,

        "Public Identifier":
            public_identifier,

        "Experience":
            experience_text,

        "Education":
            education_text,

        "Skills":
            skills_text
    }


# ============================================================
# LOCAL CONTEXT
# ============================================================

def search_local_context(
    name,
    organization,
    city
):

    if not city:

        return []


    if not organization:

        return []


    queries = [

        f'"{organization}" "{city}" initiatives',

        f'"{organization}" "{city}" projects',

        f'"{organization}" "{city}" priorities',

        f'"{organization}" "{city}" recent news'

    ]


    context_results = []


    for query in queries:

        result = search_serper(
            query
        )


        if not result:

            continue


        organic = result.get(
            "organic",
            []
        )


        for item in organic[:3]:

            context_results.append({

                "title":
                    item.get(
                        "title",
                        ""
                    ),

                "snippet":
                    item.get(
                        "snippet",
                        ""
                    ),

                "link":
                    item.get(
                        "link",
                        ""
                    )

            })


    return context_results


# ============================================================
# BUILD OPENROUTER PROMPT
# ============================================================

def build_llm_prompt(
    profile,
    local_context
):

    context_text = ""


    for item in local_context:

        context_text += (

            f"Title: "
            f"{item.get('title', '')}\n"

            f"Snippet: "
            f"{item.get('snippet', '')}\n"

            f"URL: "
            f"{item.get('link', '')}\n\n"

        )


    return f"""

CONTACT INFORMATION
===================

Name:
{profile.get("Full Name", "")}

Headline:
{profile.get("Headline", "")}

Current Title:
{profile.get("Title", "")}

Organization:
{profile.get("Organization", "")}

City:
{profile.get("City", "")}

Location:
{profile.get("Location", "")}

Country:
{profile.get("Country", "")}


CAREER EXPERIENCE
=================

{profile.get("Experience", "")}


EDUCATION
=========

{profile.get("Education", "")}


SKILLS
======

{profile.get("Skills", "")}


LOCAL WEB SEARCH RESULTS
========================

{context_text}


TASK
====

1. Write a professional background summary in 2 to 3 lines.

2. Identify the contact's department based ONLY on supplied evidence.

3. Classify the contact into EXACTLY ONE Department Bucket.

4. Select the closest matching Sub Function.

5. Write ONE short relevant Local Context sentence.

6. Calculate confidence from 0.00 to 1.00.

7. NEVER invent facts.

8. If evidence is insufficient, use empty values.

9. Department Bucket MUST be one of the allowed values.

10. Sub Function MUST belong to the selected bucket.


DEPARTMENT BUCKETS
==================

Clerk's Office
Zoning and Planning
Accounting
Public Works
Human Resources
Public Records
IT
Forms


SUB FUNCTIONS
=============

Clerk's Office:
- Meeting Packets
- Ordinance Approval
- Minutes Archive
- Public Records Requests

Zoning and Planning:
- Permit Applications
- Site Plans
- Review Routing
- GIS Lookup
- Planning Commission Approval

Accounting:
- AP Invoice Processing
- Purchasing
- Contract Routing

Public Works:
- Work Orders
- Capital Projects
- Asset Documentation
- Fleet Maintenance
- Road Projects

Human Resources:
- Personnel Files
- Hiring
- Onboarding
- Performance Reviews

Public Records:
- FOIA
- Open Records
- Automated Routing
- Deadline Tracking
- Redaction Workflow

IT:
- Help Desk Requests
- Change Management
- Asset Documentation
- SOP Library

Forms:
- Permit Request
- Vacation Request
- Citizen Complaint
- Purchase Request
- Public Records Request


RETURN ONLY VALID JSON

{{
    "background": "",
    "department": "",
    "department_bucket": "",
    "sub_function": "",
    "local_context": "",
    "confidence": 0.0
}}

"""


# ============================================================
# OPENROUTER
# ============================================================

def call_openrouter(
    profile,
    local_context
):

    if not OPENROUTER_API_KEY:

        print(
            "ERROR: OPENROUTER_API_KEY missing"
        )

        return None


    prompt = build_llm_prompt(

        profile,

        local_context

    )


    headers = {

        "Authorization":
            f"Bearer {OPENROUTER_API_KEY}",

        "Content-Type":
            "application/json"

    }


    payload = {

        "model":
            OPENROUTER_MODEL,

        "messages": [

            {

                "role":
                    "system",

                "content":
                    """
You are a professional contact research
and workflow classification assistant.

Use ONLY supplied information.

Never invent facts.

Return ONLY valid JSON.
"""

            },

            {

                "role":
                    "user",

                "content":
                    prompt

            }

        ],

        "temperature":
            0.1

    }


    try:

        print(
            "Running OpenRouter..."
        )


        response = requests.post(

            OPENROUTER_URL,

            headers=headers,

            json=payload,

            timeout=90

        )


        response.raise_for_status()


        data = response.json()


        content = (

            data
            .get(
                "choices",
                [{}]
            )[0]
            .get(
                "message",
                {}
            )
            .get(
                "content",
                ""
            )

        )


        if not content:

            print(
                "OpenRouter returned empty response"
            )

            return None


        return parse_json_response(
            content
        )


    except Exception as e:

        print(
            "OpenRouter Error:",
            e
        )

        return None


# ============================================================
# PARSE JSON
# ============================================================

def parse_json_response(
    content
):

    try:

        content = content.strip()


        if content.startswith(
            "```"
        ):

            content = content.replace(
                "```json",
                ""
            )

            content = content.replace(
                "```",
                ""
            )

            content = content.strip()


        return json.loads(
            content
        )


    except Exception as e:

        print(
            "JSON Parse Error:",
            e
        )

        print(
            "LLM Raw Response:",
            content
        )

        return None


# ============================================================
# VALIDATION
# ============================================================

def validate_result(
    ai_result,
    profile,
    linkedin_url,
    original_name
):

    reasons = []


    # --------------------------------------------------------
    # LINKEDIN
    # --------------------------------------------------------

    if not linkedin_url:

        reasons.append(
            "LinkedIn not found"
        )


    # --------------------------------------------------------
    # PROFILE
    # --------------------------------------------------------

    if not profile:

        reasons.append(
            "Incomplete profile information"
        )

    else:

        if not profile.get(
            "Full Name"
        ):

            reasons.append(
                "Name missing"
            )


        if not profile.get(
            "Title"
        ):

            reasons.append(
                "Role missing"
            )


        if not profile.get(
            "City"
        ):

            reasons.append(
                "City missing"
            )


    # --------------------------------------------------------
    # LLM
    # --------------------------------------------------------

    if not ai_result:

        reasons.append(
            "LLM failed"
        )

        return {

            "Flag":
                "YES",

            "Flag Reason":
                "; ".join(
                    dict.fromkeys(
                        reasons
                    )
                )

        }


    # --------------------------------------------------------
    # BACKGROUND
    # --------------------------------------------------------

    background = str(

        ai_result.get(
            "background",
            ""
        )

    ).strip()


    if not background:

        reasons.append(
            "Biography missing"
        )


    # --------------------------------------------------------
    # DEPARTMENT
    # --------------------------------------------------------

    department = str(

        ai_result.get(
            "department",
            ""
        )

    ).strip()


    if not department:

        reasons.append(
            "Department unclear"
        )


    # --------------------------------------------------------
    # BUCKET
    # --------------------------------------------------------

    bucket = str(

        ai_result.get(
            "department_bucket",
            ""
        )

    ).strip()


    if bucket not in VALID_BUCKETS:

        reasons.append(
            "Department bucket unclear"
        )


    # --------------------------------------------------------
    # SUB FUNCTION
    # --------------------------------------------------------

    sub_function = str(

        ai_result.get(
            "sub_function",
            ""
        )

    ).strip()


    if bucket in VALID_SUBFUNCTIONS:

        if sub_function not in VALID_SUBFUNCTIONS[bucket]:

            reasons.append(
                "Sub function invalid for department"
            )

    elif not sub_function:

        reasons.append(
            "Sub function unclear"
        )


    # --------------------------------------------------------
    # CONFIDENCE
    # --------------------------------------------------------

    try:

        confidence = float(

            ai_result.get(
                "confidence",
                0
            )

        )

    except Exception:

        confidence = 0


    if confidence < 0.80:

        reasons.append(
            "Low confidence"
        )


    # --------------------------------------------------------
    # FINAL
    # --------------------------------------------------------

    if reasons:

        return {

            "Flag":
                "YES",

            "Flag Reason":
                "; ".join(

                    dict.fromkeys(
                        reasons
                    )

                )

        }


    return {

        "Flag":
            "NO",

        "Flag Reason":
            ""

    }


# ============================================================
# APPEND ONE RESULT TO CSV
# ============================================================

def append_result_to_csv(
    final_row,
    output_file
):

    result_df = pd.DataFrame(
        [final_row]
    )


    # --------------------------------------------------------
    # FILE EXISTS
    # --------------------------------------------------------

    if os.path.exists(
        output_file
    ):

        # Make sure columns match existing CSV
        try:

            existing_columns = pd.read_csv(
                output_file,
                nrows=0,
                encoding="utf-8-sig"

            ).columns.tolist()
        except UnicodeDecodeError:

            try:

                existing_columns = pd.read_csv(
                output_file,
                nrows=0,
                encoding="cp1252"
                ).columns.tolist()
      
            except Exception as e:

                print(
                "CSV header read error:",
                e
                )

                existing_columns = result_df.columns.tolist()

        except Exception as e:

            print(
            "CSV header read warning:",
            e
            )

            # Add missing columns
            for column in existing_columns:

                if column not in result_df.columns:

                    result_df[column] = ""


            # Keep existing column order
            result_df = result_df.reindex(
                columns=existing_columns
            )


        result_df.to_csv(

            output_file,

            mode="a",

            header=False,

            index=False,

            encoding="utf-8-sig"

        )


        print(
            "Record appended to:",
            output_file
        )


    # --------------------------------------------------------
    # FILE DOES NOT EXIST
    # --------------------------------------------------------

    else:

        result_df.to_csv(

            output_file,

            mode="w",

            header=True,

            index=False,

            encoding="utf-8-sig"

        )


        print(
            "Created:",
            output_file
        )


# ============================================================
# READ INPUT FILE
# ============================================================

def read_input_file(
    input_file
):

    if not os.path.exists(
        input_file
    ):

        raise FileNotFoundError(
            f"Input file not found: {input_file}"
        )


    extension = os.path.splitext(
        input_file
    )[1].lower()


    if extension == ".xlsx":

        return pd.read_excel(
            input_file
        )


    if extension == ".csv":

        return pd.read_csv(
            input_file
        )


    raise ValueError(
        "Only .xlsx and .csv files are supported."
    )


# ============================================================
# MAIN
# ============================================================

def main(
    input_file,
    output_file="output.csv"
):

    print()
    print("=" * 70)
    print("Starting LinkedIn enrichment...")
    print("=" * 70)


    # --------------------------------------------------------
    # READ INPUT
    # --------------------------------------------------------

    try:

        df = read_input_file(
            input_file
        )

    except Exception as e:

        print()
        print("ERROR:")
        print(e)

        return


    total = len(df)


    print(
        f"Input file: {input_file}"
    )

    print(
        f"Total contacts: {total}"
    )

    print(
        f"Output file: {output_file}"
    )


    # --------------------------------------------------------
    # PROCESS CONTACTS
    # --------------------------------------------------------

    for index, row in df.iterrows():

        print()
        print("=" * 70)

        print(
            f"[{index + 1}/{total}] Processing contact"
        )


        # ----------------------------------------------------
        # ORIGINAL DATA
        # ----------------------------------------------------

        name = str(

            row.get(
                "Name",
                ""
            )

        ).strip()


        company = str(

            row.get(
                "Organization",
                ""
            )

        ).strip()


        email = str(

            row.get(
                "Email",
                ""
            )

        ).strip()


        print(
            "Name:",
            name
        )

        print(
            "Organization:",
            company
        )


        # ----------------------------------------------------
        # STEP 1 - SERPER
        # ----------------------------------------------------

        linkedin = ""


        queries = build_query(

            name,

            company,

            email

        )


        for query in queries:

            print(
                "Searching:",
                query
            )


            result = search_serper(
                query
            )


            linkedin = find_linkedin(
                result
            )


            if linkedin:

                break


            time.sleep(1)


        print(
            "LinkedIn:",
            linkedin
        )


        # ----------------------------------------------------
        # STEP 2 - APIFY
        # ----------------------------------------------------

        profile = {}


        if linkedin:

            raw_profile = (

                scrape_linkedin_with_apify(

                    linkedin,

                    index + 1

                )

            )


            if raw_profile:

                profile = extract_profile_data(
                    raw_profile
                )


                print(
                    "Profile extracted:"
                )


                print(
                    "  Name:",
                    profile.get(
                        "Full Name",
                        ""
                    )
                )


                print(
                    "  Title:",
                    profile.get(
                        "Title",
                        ""
                    )
                )


                print(
                    "  City:",
                    profile.get(
                        "City",
                        ""
                    )
                )


                print(
                    "  Location:",
                    profile.get(
                        "Location",
                        ""
                    )
                )


                print(
                    "  Organization:",
                    profile.get(
                        "Organization",
                        ""
                    )
                )


            else:

                print(
                    "Apify failed"
                )


        # ----------------------------------------------------
        # STEP 3 - LOCAL CONTEXT
        # ----------------------------------------------------

        local_context = []


        if profile:

            context_name = (

                profile.get(
                    "Full Name"
                )

                or name

            )


            context_company = (

                profile.get(
                    "Organization"
                )

                or company

            )


            context_city = (

                profile.get(
                    "City"
                )

                or ""

            )


            local_context = search_local_context(

                context_name,

                context_company,

                context_city

            )


            print(
                "Local context results:",
                len(local_context)
            )


        # ----------------------------------------------------
        # STEP 4 - OPENROUTER
        # ----------------------------------------------------

        ai_result = None


        if profile:

            ai_result = call_openrouter(

                profile,

                local_context

            )


        # ----------------------------------------------------
        # STEP 5 - VALIDATION
        # ----------------------------------------------------

        validation = validate_result(

            ai_result,

            profile,

            linkedin,

            name

        )


        print(
            "Flag:",
            validation["Flag"]
        )


        print(
            "Flag Reason:",
            validation["Flag Reason"]
        )


        # ----------------------------------------------------
        # STEP 6 - PRESERVE ORIGINAL ROW
        # ----------------------------------------------------

        final_row = row.to_dict()


        # ----------------------------------------------------
        # LINKEDIN
        # ----------------------------------------------------

        final_row[
            "LinkedIn URL"
        ] = (

            profile.get(
                "LinkedIn URL"
            )

            or linkedin

        )


        # ----------------------------------------------------
        # TITLE
        # ----------------------------------------------------

        final_row[
            "Title"
        ] = (

            profile.get(
                "Title"
            )

            or row.get(
                "Title",
                ""
            )

        )


        # ----------------------------------------------------
        # CITY
        # ----------------------------------------------------

        final_row[
            "City"
        ] = (

            profile.get(
                "City"
            )

            or row.get(
                "City",
                ""
            )

        )


        # ----------------------------------------------------
        # FULL LOCATION
        # ----------------------------------------------------

        final_row[
            "Full Location"
        ] = profile.get(
            "Location",
            ""
        )


        # ----------------------------------------------------
        # CURRENT ORGANIZATION
        # ----------------------------------------------------

        final_row[
            "Current Organization"
        ] = (

            profile.get(
                "Organization"
            )

            or company

        )


        # ----------------------------------------------------
        # BACKGROUND
        # ----------------------------------------------------

        final_row[
            "Background"
        ] = (

            ai_result.get(
                "background",
                ""
            )

            if ai_result

            else ""

        )


        # ----------------------------------------------------
        # DEPARTMENT
        # ----------------------------------------------------

        final_row[
            "Department"
        ] = (

            ai_result.get(
                "department",
                ""
            )

            if ai_result

            else ""

        )


        # ----------------------------------------------------
        # DEPARTMENT BUCKET
        # ----------------------------------------------------

        final_row[
            "Department Bucket"
        ] = (

            ai_result.get(
                "department_bucket",
                ""
            )

            if ai_result

            else ""

        )


        # ----------------------------------------------------
        # SUB FUNCTION
        # ----------------------------------------------------

        final_row[
            "Sub Function"
        ] = (

            ai_result.get(
                "sub_function",
                ""
            )

            if ai_result

            else ""

        )


        # ----------------------------------------------------
        # LOCAL CONTEXT
        # ----------------------------------------------------

        final_row[
            "Local Context"
        ] = (

            ai_result.get(
                "local_context",
                ""
            )

            if ai_result

            else ""

        )


        # ----------------------------------------------------
        # CONFIDENCE
        # ----------------------------------------------------

        final_row[
            "Confidence"
        ] = (

            ai_result.get(
                "confidence",
                0
            )

            if ai_result

            else 0

        )


        # ----------------------------------------------------
        # FLAG
        # ----------------------------------------------------

        final_row[
            "Flag"
        ] = validation[
            "Flag"
        ]


        # ----------------------------------------------------
        # FLAG REASON
        # ----------------------------------------------------

        final_row[
            "Flag Reason"
        ] = validation[
            "Flag Reason"
        ]


        # ----------------------------------------------------
        # SAVE IMMEDIATELY
        # ----------------------------------------------------

        append_result_to_csv(

            final_row,

            output_file

        )


        print(
            f"Saved record {index + 1}/{total}"
        )


        # ----------------------------------------------------
        # DELAY
        # ----------------------------------------------------

        time.sleep(2)


    # ========================================================
    # DONE
    # ========================================================

    print()
    print("=" * 70)
    print("DONE")
    print("=" * 70)

    print(
        f"Total contacts processed: {total}"
    )

    print(
        f"Output: {output_file}"
    )


# ============================================================
# RUN
# ============================================================

def parse_args():
    parser = argparse.ArgumentParser(
        description="Run LinkedIn contact enrichment."
    )
    parser.add_argument(
        "input_file",
        nargs="?",
        default=os.getenv("ENRICHMENT_INPUT_FILE", "SPS-BMS1.xlsx"),
        help="Input .xlsx or .csv file."
    )
    parser.add_argument(
        "--output",
        dest="output_file",
        default=os.getenv("ENRICHMENT_OUTPUT_FILE", "output.csv"),
        help="Output CSV file."
    )
    return parser.parse_args()


if __name__ == "__main__":

    try:

        args = parse_args()

        main(
            input_file=args.input_file,
            output_file=args.output_file
        )


    except KeyboardInterrupt:

        print()
        print(
            "Process stopped by user."
        )


    except Exception as e:

        print()
        print(
            "ERROR:"
        )

        print(
            e
        )
