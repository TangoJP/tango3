#
# 時々単語収集 
#

import pandas as pd
import json


last_week = '''
    SELECT *
    FROM words
    WHERE last_appearance >= (NOW() - '7 days'::INTERVAL)
    AND source = 'BBC'
    AND category = 'business'
    ORDER BY num_appearance_cumulative DESC
'''