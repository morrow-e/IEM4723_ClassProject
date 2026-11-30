Project Report


Required sections

Title, team, and repository URL:

	Chicago Crash Data

	Morrow Entrekin, Elanor Mehen, Abby Emert

	https://github.com/morrow-e/IEM4723_ClassProject/tree/main


Problem statement and stakeholders. Updated from the proposal if the scope changed:

The City of Chicago saw multiple crashes related to various factors. Using the Traffic Crashes data set, we created an information system that enables the more efficient reporting of Chicago crash data and insights from that data. The Streamlit dashboard we created highlights statistics about the crashes to provide insights that will be helpful to government workers as well as informed Chicago drivers.​


System architecture. The same diagram used in the presentation, with a paragraph explaining the flow of a single user request through the system.

As a user accesses the crash data dashboard, Docker maps to port 8501 for the Streamlit container. The user can select filters and interact with the data charts on the dashboard. Streamlit converts each input into a data request. First, a cached request is sent to the Redis container on port 6379. If the result is already stored, the result is provided by Redis. If the result is not already stored, a request is sent to the MySQL container on port 3306 via a SQL query. Streamlit takes the result and shows a chart with the resulting data to the user on the dashboard. As the user interacts with the dashboard and changes filters, the process repeats.

Database design. (represented as charts)

(Cleaned data information here) The team dedicated 5 tables to different metrics reported in the data set. The 5 tables are Crash_Facts, Crash_Conditions, 

The relational schema, with primary and foreign keys marked.


The normal form reached, and justification for any design choice that departs from it.


The NoSQL component, if used, and why that data lives there.


Containerization. The services, images, ports, volumes and network. State which registry hosts your images.


Dashboard. What questions it answers, and which chart type answers each one and why. This is where the material from Lectures 14 through 18 is applied.


Data. Source, volume, and attribution. No credit is given for data whose source is not stated.


System capabilities. What the finished system does, stated concretely with measured numbers where possible.


Scope for improvement. What you would build next, and what you would do differently.


Individual contributions. A table of team members against the work they did, with commit counts or ranges. You must plot commits on a bar graph by team member when you submit your report.


