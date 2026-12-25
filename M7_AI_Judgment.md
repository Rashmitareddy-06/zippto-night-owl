# M7 – AI Judgment
## Zippto Night Owl Project

### 1. Where AI Helped

AI tools were used as a coding and analysis assistant throughout the Zippto Night Owl project.

- **Data cleaning (M1):** Helped understand pandas operations for removing duplicates, handling missing values, standardizing city names and processing timestamps.
- **Unit economics (M2):** Helped develop the calculations for net revenue, rider costs, packaging costs, night store costs and contribution margin.
- **Business analysis (M3):** Helped structure the 12 business questions into Python calculations and readable reports.
- **Experiment analysis (M4):** Helped calculate night orders per assigned user and percentage lift between free-delivery and control groups.
- **Dashboard (M5):** Helped build the Streamlit dashboard, troubleshoot Python errors and implement interactive filters and report downloads.
- **CFO memo (M6):** Helped organize the findings into business insights and recommendations.

AI accelerated development, but the final decisions and interpretation were based on the project's data and calculations.

### 2. How I Checked AI-Generated Work

I did not accept AI-generated code or conclusions without verification.

I used the following checks:

1. Executed Python scripts and checked whether they completed successfully.
2. Compared row counts before and after cleaning.
3. Verified that duplicate order IDs and exact duplicate rows were removed.
4. Checked timestamp conversion to IST because the night-order definition depends on the correct time zone.
5. Recalculated key business metrics using the cleaned datasets.
6. Compared dashboard figures with the saved CSV reports.
7. Checked experiment group sizes against the assignment dataset.
8. Verified that the dashboard filters returned the expected city and hour results.

For example, the experiment calculation used all assigned users as the denominator, including assigned users who placed no night orders.

### 3. One Place Where AI Was Wrong

During dashboard development, AI initially suggested an hourly filter that included hour 4 in the night period.

However, the project defines night orders as 00:00 to 04:00 IST, meaning the interval is:

**00:00 inclusive and 04:00 exclusive.**

Therefore, the correct hourly values are 0, 1, 2 and 3. Hour 4 belongs to the day period.

I corrected the filter to use the appropriate hour range and tested it using the dashboard.

This example showed me that AI can misunderstand business definitions even when its code looks technically correct. Human verification against the original requirements is essential.

### 4. Final Reflection

AI was useful for learning, coding, debugging and communicating analytical findings. However, it was not treated as the final authority.

I learned that a data analyst must understand the business problem, verify calculations, question unexpected results and take responsibility for the final conclusions.

**My key learning:** AI can accelerate analysis, but data validation and business judgment must remain with the analyst.