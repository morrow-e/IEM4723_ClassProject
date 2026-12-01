# Project Report


## Required sections

### Title, team, and repository URL:

	Chicago Crash Data

	Morrow Entrekin, Elanor Mehen, Abby Emert

	https://github.com/morrow-e/IEM4723_ClassProject/tree/main


### Problem statement and stakeholders. Updated from the proposal if the scope changed:

The City of Chicago saw multiple crashes related to various factors. Using the Traffic Crashes data set, we created an information system that enables the more efficient reporting of Chicago crash data and insights from that data. The Streamlit dashboard we created highlights statistics about the crashes to provide insights that will be helpful to government workers as well as informed Chicago drivers.​


### System architecture. The same diagram used in the presentation, with a paragraph explaining the flow of a single user request through the system.

As a user accesses the crash data dashboard, Docker maps to port 8501 for the Streamlit container. The user can select filters and interact with the data charts on the dashboard. Streamlit converts each input into a data request. First, a cached request is sent to the Redis container on port 6379. If the result is already stored, the result is provided by Redis. If the result is not already stored, a request is sent to the MySQL container on port 3306 via a SQL query. Streamlit takes the result and shows a chart with the resulting data to the user on the dashboard. As the user interacts with the dashboard and changes filters applied, the process repeats.


### Database design. (represented as charts) 
#### The relational schema, with primary and foreign keys marked.
#### The normal form reached, and justification for any design choice that departs from it.

To clean the data, the team set a criteria that the crash report must have a statement given by a witness (which is represented by 'Y' within that section of the data). Any data point that had 'N' listed for statement or a null/blank statement was removed. This brought the number of data points from over a million to 22,115. The team then dedicated 5 tables to different metrics reported in the data set. The 5 tables are Crash_Facts, Crash_Conditions, Crash_Locations, Crash_Injuries, and Crash_Causes. Crash_Facts has the primary key crash_record_id. The key crash_record_id acts as both the primary key and foriegn key for all other tables, which point back to Crash_Facts. Each table contains 22,115 records, as previously mentioned.

The Normal Form for this design is third normal form (3NF) where all non-key columns depend on the whole key exclusively. The team chose for each table to point back to Crash_Facts to keep the relationships between table simple.


### Containerization. The services, images, ports, volumes and network. State which registry hosts your images.

The team used Docker to run the application and database services in separate containers. A dockerfile was created to define the Streamlit environment, install python dependencies, and launch the dashboard on Streamlit. The docker-compose.yml was used to coordinate Streamlit, MySQL, and Redis, and allows these services to communicate.


### Dashboard. What questions it answers, and which chart type answers each one and why. This is where the material from Lectures 14 through 18 is applied.

The Streamlit dashboard is composed of multiple tabs that answer questions about when crashes took place, where crashes took place, what kind of crash occurred, the weather condition when the crashed occurred, and more. The questions that are answered, which chart type is chosen for each question, and why the chart type was chosen is depicted in the following chart:


### Data. Source, volume, and attribution. No credit is given for data whose source is not stated.

The data was found on the following site: https://catalog.data.gov/dataset/traffic-crashes-crashes?from_hint=eyJxIjoiY2hpY2FnbyBjcmFzaCJ9 with over a million data points which was reduced to 22,115 data points with data cleaning techniques.


### System capabilities. What the finished system does, stated concretely with measured numbers where possible.

The finished system turns Chicago crash records into an interactive dashboard that anyone can open in a browser. A single Docker Compose command starts the dashboard, the relational database, and the cache together. The system stores crash data in five linked MySQL tables with 22,115 records each, provides an interactive Streamlit dashboard at localhost:8503 with charts and statistics about the crashes, caches repeated queries in Redis so the database is not queried again for the same request, and runs as a public Streamlit Cloud app that reads the combined CSV file directly.


### Scope for improvement. What you would build next, and what you would do differently.

The team would like to build in a chat bot to the dashboard next for the purpose of supplying users with the conversational data analytics option. The team would then expand to other large city across the country to report to a larger audience. In terms of completing the project differently, the team would like to implement more complex data structures and improve communication amongst team members.


### Individual contributions. A table of team members against the work they did, with commit counts or ranges. You must plot commits on a bar graph by team member when you submit your report.
Commits by team member:
|Morrow Entrekin|Elanor Mehen|Abby Emert|
|:---|:---|:---|
|21|57|26|
