#!/usr/bin/env python
# coding: utf-8

# In[1]:


import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import requests
import logging


# In[2]:


logging.basicConfig(
    filename='covid_pipeline.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)


# In[3]:


logging.info("Fetching COVID data...")
url="https://disease.sh/v3/covid-19/countries"
try:
    response=requests.get(url)
    response.raise_for_status()
    data=response.json()
    logging.info("API data fetched successfully.")
except Exception as e:
    logging.error(f"failed to fetch API data {e}")
    data=[]


# In[4]:


stats = []

for item in data:
    country = item.get("country", "unknown")
    cases = item.get("cases", 0)
    deaths = item.get("deaths", 0)
    recovered = item.get("recovered", 0)
    active = item.get("active", 0)
    population = item.get("population", 0)

    stats.append({
        "Country": country,
        "cases": cases,
        "deaths": deaths,
        "recovered": recovered,
        "active": active,
        "population": population
    })


# In[5]:


df=pd.DataFrame(stats)
df.info()
df.head()
logging.info(f"Extracted {len(df)} countries.")



# In[6]:


try:
    #remove countries with zero or missing data
    df= df[df["cases"] > 0]
    #created a column deathrate and then divided deaths and case and convert to % then round up to 2 decimals
    df["death_rate_%"]=round(df["deaths"] / df["cases"] * 100,2)
    df["recovery_rate_%"]=round(df["recovered"] / df["cases"] *100,2)
    ##compute cases per million for fair comparison
    df["cases_per_million"]= round(df["cases"] / df["population"] *1_000_000, 2)
    logging.info("Data cleaned and new columns calculated.")
except Exception as e:
    logging.error(f"Error during cleaning/calculation: {e}")


# In[7]:


df_top_cases= df.sort_values(by= "cases", ascending= False).head(10)
df_top_death_rate= df.sort_values(by="death_rate_%", ascending= False). head(10)
print("Top 10 Countries by Total Cases:")
print(df_top_cases[["Country","cases","deaths","death_rate_%"]])
print()



# In[8]:


#ensure plotting woorks
plt.figure(figsize=(10,6))
plt.barh(df_top_cases["Country"],df_top_cases["cases"], color="steelblue")
plt.xlabel("Total Cases")
plt.ylabel ("cases")
plt.title("Top 10 Countries by COVID-19 cases")
plt.gca().invert_yaxis() #put the highest countrywith most cases on top(purpose)
plt.tight_layout()  #prevent overlap
plt.show()


# In[9]:


plt.figure(figsize= (10,6))
plt.barh(df_top_death_rate["Country"], df_top_death_rate["death_rate_%"], color="coral")
plt.xlabel("Death Rate (%)")
plt.ylabel("Country")
plt.title("Top 10 Countries by COVID-19 Death Rate")
plt.gca().invert_yaxis()
plt.tight_layout()
plt.show()


# In[10]:


plt.savefig("top_cases_chart.png")
plt.close()
plt.figure(figsize= (10,6))
plt.barh(df_top_death_rate["Country"], df_top_death_rate["death_rate_%"], color="coral")
plt.xlabel("Death Rate (%)")
plt.ylabel("Country")
plt.title("Top 10 Countries by COVID-19 Death Rate")
plt.gca().invert_yaxis()
plt.tight_layout()
plt.savefig("top_deathrate_chart.png")
plt.close()
logging.info("Charts saved successfuly.")


# In[11]:


try:
    df.to_csv("covid_stats.csv", index=False)
    df_top_cases.to_csv("covid_top_cases.csv", index= False)
    df_top_death_rate.to_csv("covid_top_death_rate.csv", index= False)
    logging.info("ALL CSV files saved successfully.")
except Exception as e:
    logging.error(f"Error saving CSV: {e}")


# In[ ]:





# In[ ]:




