select s.campaign_id, c.campaign_sk, s.spend_date, s.channel, s.spend, s.impressions, s.clicks, s.conversions
from {{ ref('stg_campaign_spend') }} s join {{ ref('dim_campaigns') }} c using(campaign_id)
