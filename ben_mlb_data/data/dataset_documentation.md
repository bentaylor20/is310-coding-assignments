# MLB Free-Agent Contracts and Birth Country, 2024-2025 and 2025-2026: Dataset Documentation
Author: Ben Taylor  
Dataset file: my_contracts_final.csv

## 1. The Dataset

One row per MLB free-agent contract signed in two offseasons, 2024-2025 and 2025-26. Each row records the player’s birth country, their contract terms (length and value), and the player’s WAR (wins above replacement), along with other general information on the player. I built this dataset with the intent to explore whether a players birth country (US-born vs Non-US-born) is related to contract value, following the approach by Masella (2017), who regressed log average annual value on contract length, WAR and a race column. I differed from Masella as I chose nationality in place of race, and analyzed a different range of data. It is important to note that this dataset does not measure race, and nationality is merely a rough stand-in for the cultural questions I aimed to answer initially.

## 2. Cultural Sources

Three major cultural sources were used to collect the data that is represented in this dataset.

| Data | Sources | Tools |
| :---- | :---- | :---- |
| Contract Information (players, new team, length, value) | Bleacher Report “MLB Free Agent Tracker” articles | Created a python scraper, scrape_contracts.py This scraper reads each slide and pulls information on the free agent signing. |
| Prior-season performance (WAR, position, age, former team) | Baseball-Reference standard batting and pitching stat tables for the 2024 and 2025 seasons | Exported Baseball-References tables into CSV files which were then joined together using merge_stats.py |
| Birth Country (nationality) | Lahman Baseball Database, People table, field birthCountry | Extracted data on the free-agent signings listed birth country from Lahman’s collected database  |

## 3. Transformation Steps
- **Scrape:** scrape_contracts.py scraped every slide of the Bleacher Report articles and wrote scraped_3yr.csv. It pulled out player names, new team, contract years, and dollar value of contract, as well as recording what offseason it was.
- **Removed non-contract rows:** I made the decision to exclude and drop all trades and extensions that were listed in these offseasons. Minor league deals were also excluded because I wanted major-league contracts only, as the minor league would heavily skew the data.
- **Join Statistics:** Using merge_stats.py, each player extracted from the Bleacher Report articles was matched to their row in the Baseball Reference export for the season before they signed, and also joined to their birth country value in the Lahman dataset.
- **Filled missing terms by hand:** My initial dataset after using these two Python scripts contained many missing values from information that the articles did not contain. To fill in these missing values, I went and found credible details from ESPN and [MLB.com](http://MLB.com) on contract values. I went in and filled out this information by hand. I also decided to drop every statistic category that was not WAR, as WAR is an accumulation of almost all statistics and is widely considered one of the best measures of a player's success. I also had to manually drop some player contracts that were signed to minor-league contracts that snuck past the original Python scripts.
- **Compute AAV:** The AAV column had many missing values that needed to be filled out by hand. To find these, the contract value was divided by the contract years to find the average value.
- **Export:** I exported the dataset from a numbers document for the editing stage into a final CSV.

## 4. Fields

| Field | Type | Meaning |
| :---- | :---- | :---- |
| id | text | Row Identifier to give each row a unique id |
| offseason | text | 2024-2025 or 2025-2026 offseason |
| stats_season | int | List which seasons' stats are used |
| player | text | Player name |
| nationality | text | Birth country from Lahman dataset |
| pos | text | Position as listed on Baseball-Reference |
| age | int | Age in the stats season |
| team_prev | text | Team abbreviation from stats season |
| new_team | text | Team they signed with |
| contract_years | int | Length of the contract in years |
| total_value_usd_m | int | Total value in millions of US dollars |
| aav_usd_m | int | Average annual value in millions of US dollars |
| war_prev | int | Baseball-Reference WAR as listed in the stats season |
| war_type | text | batting or pitching, to identify if the player is primarily a batter or a pitcher |
| source_id | text | Which tracker the row came from: BLEACHER for 2024-2025, BR2025 for 2025-2026 article |

## 5. Interpretative Decisions
* Nationality = birth country: A player’s birth country says nothing about their citizenship, ethnicity, race, language, or how the player identifies. A player born in the Dominican Republic and one born in Japan are grouped together as “non-US.” Puerto Rico is a US territory but is recorded by Lagman as its own country value, so I kept it as such.
* Major League Deals Only: Contracts that were the result of extensions, a trade, or minor-league deals were not included in the data. This was determined by the sources definition of the contracts and whether it was listed as major-league or minor-league deal.
* Two offseasons compared to three: Initially I aimed to compare three offseasons, however, I determined that two offseasons had more than enough signings to perform research on, thus eliminating the third offseason.
* WAR as the performance measure: I used Baseball-Reference WAR from the season before signing as my ultimate measure of a players performance, following what Nasella did. A one-season WAR can differ highly for hitters and pitchers, and doesn’t include the element of age, injury, or popularity that is important in a player signing a contract.

## 6. Limitations
* Small sample and short window: 153 contracts over two offseasons were found. Only 55 were non-US players, leading to wide uncertainty over any statistical differences that are found
* One source for contract terms: Bleacher Report was the main official source used for tracking contract terms.
* Missing WAR: 12 rows had no WAR, coming from players who came from overseas or had been out of the MLB for a couple years before signing their contract.
* Nationality is not race: It cannot test discrimination on race, and the “non-US” group combines very different histories.

## 7. Reuse Conditions
* Contract data was collected from Bleacher Report, adhering to their robots.txt file. Anyone reusing it should check Bleacher Report’s terms and should only use them if they align with their terms.
* Lahman Database must be credited if used in any research.