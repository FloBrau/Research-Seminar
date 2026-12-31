# Does the rise of AI adoption create a scientific monoculture?

Code and data used for the paper _Does the rise of AI adoption create a scientific monoculture?_ (Braunegg, Florian; Draxler, Vanessa; Knapp, Kerstin; Rappold, David, 2026). 

## Scripts

The scripts and data are ordered chronologically. Most steps exist twice: Once for All (for all Scopus journals, base sample) and once for Engineering (analysis sample).

- **01_ExtractJournals…** &ensp; Extract Scopus journals with their ASJC categories from the Scopus source list.
- **02_OpenAlexJournalMapping…** &ensp; Match the Scopus journals to OpenAlex IDs via their ISSN/EISSN.
- **03_DrawSample…** &ensp; Draw the yearly article samples from OpenAlex.
- **04_GetCitations…** &ensp; Retrieve the works cited by the sampled articles.
- **05_CitationsASJC…** &ensp; Assign ASJC categories to the cited works if they have some.
- **06_AIClassification** &ensp;Classify articles as AI or non-AI with the model of Hao et al. (2026).
- **07_SimilarityMatrix** &ensp; Compute the similarity matrix from the base sample.
- **08_Interdisciplinarity_RaoStirling** &ensp; Compute the Integration Score _I_ per article. 
- **09_BuildAnalysisData** &ensp; Intermediate step to build the data set for the analysis.
- **10_AnalysisBootstrap…** &ensp; Compare the Integration Score _I_ and the Citation Concentration Index _γ_ between AI and non-AI articles. 

## Running the code
1. Install the requirements (Python): `pip install -r requirements.txt`.
2. The scripts 02-04 need an OpenAlex API key. You need to enter your own key in the line `KEY = "API_KEY_HERE"`. The cost of the requests of the whole code is around 10€. Make sure you have enough money deposited on OpenAlex.
3. All scripts need to be run in order and from the repository folder (paths are relative to this folder).
##
Note: OpenAlex is updated continuously, so running scripts 02–04 again will not return exactly the same data as in the paper.

Source:\
Hao, Q., Xu, F., Li, Y., & Evans, J. (2026). Artificial intelligence tools expand scientists’
impact but contract science’s focus. Nature, 649(8099), 1237–1243. https://doi.org/10.1038/s41586-025-09922-y.

