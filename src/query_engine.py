import pandas as pd

def classify_query(query):

    query = query.lower()

    dataset_keywords = [
        "top",
        "highest",
        "lowest",
        "market cap",
        "revenue",
        "price",
        "sector",
        "compare",
        "ranking",
        "earnings",
        "dividend",
        "company"
    ]

    pdf_keywords = [
        "report",
        "document",
        "pdf",
        "risk",
        "summary",
        "annual report",
        "financial report"
    ]

    # DATASET SCORE
    dataset_score = 0
    for word in dataset_keywords:
        if word in query:
            dataset_score += 1

    # PDF SCORE
    pdf_score = 0
    for word in pdf_keywords:
        if word in query:
            pdf_score += 1

    # DECISION
    if pdf_score > dataset_score:
        return "pdf"

    elif dataset_score > 0:
        return "dataset"

    else:
        return "general"

def handle_query(query, df):
    query = query.lower()
    query_type = classify_query(query)

    # -------- ATTRIBUTE MAPPING -------- #
    attr_map = {
        "market cap": "Market Cap",
        "price": "Price",
        "revenue": "Revenue",
        "earnings": "Earnings/Share",
        "p/e": "P/E Ratio",
        "pe ratio": "P/E Ratio",
        "dividend": "Dividend Yield",
        "price/sales": "Price/Sales",
        "price/book": "Price/Book"
    }

    attributes = []
    for key in attr_map:
        if key in query:
            attributes.append(attr_map[key])

    # extract number
    n = 5
    for word in query.split():
        if word.isdigit():
            n = int(word)

    # -------- 1. SINGLE ATTRIBUTE -------- #
    if "highest" in query or "lowest" in query:
        if attributes:
            attr = attributes[0]
            if "highest" in query:
                row = df.loc[df[attr].idxmax()]
                return {
                    "type": "text",
                    "data": f"{row['Name']} has the highest {attr} with value {row[attr]}"
                }
            else:
                row = df.loc[df[attr].idxmin()]
                return {
                    "type": "text",
                    "data": f"{row['Name']} has the lowest {attr} with value {row[attr]}"
                }

    # -------- 2. COMPARISON (CHECK FIRST) -------- #
    if "top" in query and "compare" in query and len(attributes) >= 3:

        selection_attr = attributes[0]
        compare_attr_1 = attributes[1]
        compare_attr_2 = attributes[2]

        # extract number
        n = 5
        for word in query.split():
            if word.isdigit():
                n = int(word)

        # STEP 1 → select top N companies
        top_df = df.sort_values(by=selection_attr, ascending=False).head(n)

        return {
            "type": "compare",
            "data": top_df,
            "selection_attr": selection_attr,
            "attr_x": compare_attr_1,
            "attr_y": compare_attr_2,
            "n": n
        }


    # -------- 3. TOP / RANKING -------- #
    if "top" in query and attributes:
        attr = attributes[0]
        result = df.sort_values(by=attr, ascending=False).head(n)

        return {
            "type": "top",
            "data": result,
            "attribute": attr,
            "n": n
        }

    # -------- 4. SPECIFIC COMPANY COMPARISON -------- #
    if "compare" in query and "top" not in query:

        matched_companies = []

        # Clean query for better matching
        clean_query = query.lower().replace(".", "").replace(",", "").strip()

        for name in df["Name"]:
            clean_name = name.lower().replace(".", "").replace(",", "").strip()

            # exact full name match
            if clean_name in clean_query:
                matched_companies.append(name)

            else:
                # safer first word match only
                first_word = clean_name.split()[0]

                # strict word boundary check
                if f" {first_word} " in f" {clean_query} ":
                    matched_companies.append(name)

        # Remove duplicates
        matched_companies = list(dict.fromkeys(matched_companies))

        matched_companies = matched_companies[:2]

        # Need at least 2 companies
        if len(matched_companies) >= 2:

            company_df = df[df["Name"].isin(matched_companies[:2])]

            # Remove duplicate attributes if any
            attributes = list(dict.fromkeys(attributes))

            # Case 1 → No attributes mentioned
            if len(attributes) == 0:
                compare_attr_1 = "Revenue"
                compare_attr_2 = "Price"

            # Case 2 → Only one attribute mentioned
            elif len(attributes) == 1:
                compare_attr_1 = attributes[0]

                if compare_attr_1 != "Price":
                    compare_attr_2 = "Price"
                else:
                    compare_attr_2 = "Revenue"

            # Case 3 → Two or more attributes mentioned
            else:
                compare_attr_1 = attributes[0]
                compare_attr_2 = attributes[1]

            return {
                "type": "compare",
                "data": company_df,
                "selection_attr": "Company Comparison",
                "attr_x": compare_attr_1,
                "attr_y": compare_attr_2,
                "n": len(company_df)
            }
    
    # -------- 4. FILTERING -------- #
    if "sector" in query:
        for sector in df["Sector"].unique():
            if sector.lower() in query:
                result = df[df["Sector"] == sector]
                return {
                    "type": "filter",
                    "data": result,
                    "message": f"Companies in {sector} sector"
                }

    if ">" in query and attributes:
        attr = attributes[0]
        value = float(query.split(">")[-1].strip())
        result = df[df[attr] > value]
        return {
            "type": "filter",
            "data": result,
            "message": f"Companies with {attr} > {value}"
        }

    # -------- 5. COMPANY SPECIFIC -------- #
    if "compare" not in query:

        clean_query = query.lower().replace(".", "").replace(",", "").strip()

        for name in df["Name"]:
            clean_name = name.lower().replace(".", "").replace(",", "").strip()

            if clean_name in clean_query:
                result = df[df["Name"] == name]

                return {
                    "type": "company",
                    "data": result,
                    "message": f"Details of {name}"
                }

    # -------- 6. AGGREGATE -------- #
    if "average" in query and attributes:
        attr = attributes[0]
        avg = df[attr].mean()
        return {
            "type": "text",
            "data": f"Average {attr} is {round(avg,2)}"
        }

    # -------- STRONGEST / WEAKEST SECTOR -------- #
    if "strongest sector" in query or "which sector is strongest" in query:
        sector_avg = df.groupby("Sector")["Market Cap"].mean()

        strongest_sector = sector_avg.idxmax()
        strongest_value = round(sector_avg.max(), 2)

        return {
            "type": "text",
            "data": f"The strongest sector is {strongest_sector} with highest average Market Cap of {strongest_value}"
        }


    if "weakest sector" in query or "which sector is weakest" in query:
        sector_avg = df.groupby("Sector")["Market Cap"].mean()

        weakest_sector = sector_avg.idxmin()
        weakest_value = round(sector_avg.min(), 2)

        return {
            "type": "text",
            "data": f"The weakest sector is {weakest_sector} with lowest average Market Cap of {weakest_value}"
        }
    
    if "sector wise" in query or "sector insights" in query:

        sector_data = df.groupby("Sector").mean(numeric_only=True)

        # ranking by average Market Cap
        ranked_sectors = sector_data.sort_values(by="Market Cap", ascending=False)

        strongest_sector = ranked_sectors.index[0]
        weakest_sector = ranked_sectors.index[-1]

        return {
            "type": "aggregate",
            "data": ranked_sectors,
            "message": f"Strongest Sector: {strongest_sector} | Weakest Sector: {weakest_sector}"
        }

    # -------- DEFAULT -------- #
    if query_type == "general":

        return {
            "type": "general",
            "data": query
        }

    return {
        "type": "llm",
        "data": query
    }