# MLB 2024-2025 Free-Agent Contracts Dataset
Ben Taylor

## The Dataset
The dataset describes the contracts signed by MLB free agents in the 2024-2025 and 2025-2026 offseason, plus each player's statistics from the season before signing and a birth country field from the Lahman database. It contains 153 rows, one per signing (49 from 2024-2025 and 104 from 2025-2026). It combines three sources:

- **Bleacher Report Free-Agent Tracker** These two articles supplied the list of players and the teams they signed with, alongside the contract length and value. For 60 rows, I had to find the contract terms by hand using ESPN and MLB.com
- **Baseball-Reference Database** This database provided the 2024 and 2025 batting and pitching statistics through an export that supplied the players statistics. The final dataset kept WAR, positon, age and previous team.
- **Lahman Baseball Database**
This database provided each player's birth country

Through this dataset, I aim to answer my larger question on whether a player's birth country (US-born vs non_US-born) is related to the value of his free-agent contract. The dataset I created was inspired by a dataset created by Masella (2017), who created his own datasets from the years 2012-2015 tracking MLB players contracts and their statistics in according years. I used his datasets as a model for what my contract dataset might contain, but did not reuse his data. I built a new dataset for two different offseasons, and his race variable is replaced with birth country.

I started out wanting to study race. The biggest challenge I faced while creating the dataset was how to represent a players race without inferring it from a photo. I could not find a solution, so I switched on a birth country column instead, which does not measure race or identity in any way.
 

## Approach
I built this dataset from scratch while also auditing some data as well.

- **Scratch:** From scratch, I created the 153 rows, scraping data from the Bleacher Report articles to create an individual row for each free agent signing. I then conducted my own research to fill in certain missing values, and added a source link to every row.
- **Audit:** I exported batting and pitching tables from Baseball Reference for 2024 and 2025 and merged them into my created dataset. I also audited Masella's (2017) dataset, as described in data_audit.md.

## How The Dataset Was Built

To create this dataset, I uwed two different webscrapers. The first one was **scrape_contracts.py**. This scraper was built in accordance to Bleacher Reports robots.txt. The scraper read the two article's  slides, and pulled out players, teams, years, contract length, and contract value. It then wrote that into **scraped_3yr.csv**. (Initial creation was for 3 years of data).

This scraper was extremely beneficial as it helped expedite the dataset creation, so I didn't have to go through every slide myself. 

This scraper is limited as it did not obtain all the data accurately and I had to double check a lot of it's inputs. 

I also used a merger, **merge_stats.py**. This merger joined the **scraped_3yr.csv** with the batting and pitching exports from Baseball Reference by player name, and added birth country from the Lahman database. It then created **my_contracts_3yr.csv** which was my first combined dataset of players, signing details, and their performance.

This merger was limited as players who aren't the only player with their name were found in both exports and their data was not copied over. This needed to be fixed by hand.

After that I edited by hand, removing certain players who were a part of trades, extensions, or minor-league deals that snuck in. I filled in missing contract values, computed missing AAV, and exported the results to **my_contracts_final.csv**, which is my final dataset.

## Dataset Columns

The dataset contains 153 rows and 15 columns.


1. id (Identifier)
2. offseason (2024-25 or 2025-26)
3. stats_season (season the stats come from)
4. player (players name)
5. nationality (players birth country)
6. pos (position)
7. age (years)
8. team_prev (previous team)
9. new_team (new team)
10. contract_years (length of contract)
11. total_value_usd_m (value of contract in millions)
12. aav_usd_m (average annual value of contract)
13. war_prev (wins above replacement)
14. war_type (identifies if player is batter or pitcher)
15. source_url (where the contract terms come from)

There are some blank values for WAR_prev coming from players who did not play in the major leagues the season before signiging, such as players from Japan and Korea. Ten rows had no WAR.

## Decisions

The biggest challenge I faced when creating this dataset was determining how to identify a players demographic. Initially, I wanted to investigate salary contracts when compared to race, however, there is no clear data listed anywhere on players race. I did not want to infer race either, so I decided to move on from that, so I decided to focus on birth country, which as flaws. It does not represent race aat all, and rather creates a whole new way of looking at salary contracts. 
I started with three offseasons but dropped 2023-24 and kept just two as it was a sufficient amount of data.

I decided to keep major-league contracts only and excluded trades, extensions, and minor-league deals. I counted guaranteed money as the contract value, not including bonuses and incentives.

I also decided to use only WAR as the performance measure, since it is widely regarded as a great tool for measuring a players performance and both batters and pitchers share it.  

## Limitations

One limitation in my dataset is the inability to represent the extra details of contracts such as opt-outs, deferrals, and bonuses. 

Another large limitation is the nationality column, which doesn't represent much besides a players country of origin.

The dataset covers only two offseasons and is overall fairly small. Ten rows also had missing WAR, mostly for non-US-born players.

# Reproducing and Reuse

Running the two scrips recreates the first stage of the dataset but not the edits I made by hand, so the final file is documented by data/dataset_documentation.md.
merge_stats.py needs the Lahman database (https://github.com/cdalzell/Lahman) placed in the same folder as the script. 
The notebook only needs the final csv to run.

Birth country is a place of birth, not an identity, and the data should not be used to judge individual players. Contract data comes from Bleacher Report and the sources in source_url, so check their terms before reusing it. The Lahman Baseball Database must be credited if used.

## References

- Masella, John. 2017. Racial Salary Discrimination in Major League Baseball: A Closer Look. Haverford College. Haverford Dataverse. https://doi.org/10.7910/DVN/ZUMXXL

- Bureau of Labor Statistics / Census Bureau, Current Population Survey race and ethnicity methodology (https://www.bls.gov/cps/rvcps03.pdf).

