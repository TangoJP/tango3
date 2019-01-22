#
# コア単語収集
#

import pandas as pd
import json
from levelup.scripts.analysis import vectorize

# Use functions in vectorize to get core vocabulary

# Some definition of 'core'-ness
# Top X most frequently appearing word
# Cumulative appearance count X %
# Document frequency higher than X
# etc etc