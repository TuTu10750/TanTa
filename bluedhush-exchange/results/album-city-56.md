# EXP56 result
Device EXP55: manual like OK; auto-like showed success but homepage not liked; 呼唤 welcome H5 card intermittent; same-city/top text delayed ~52s.
Root causes/fixes:
1. Like picked list head (may be pinned/older) and verify only iliked=1. EXP56 picks max feed_timestamp latest (Arue: topmost latest), requires resp code 200/0, verify same feed iliked=1 AND liked count increase (when previously unliked). Manual path untouched.
2. 呼唤 = BDIndexPageCoversManager floating layer H5. Block showFloatingLayerAfterNearbyPageShown + p_showFloatingLayerAds:image:finished: + p_showALinkFloatingLayerAds:image:extroInfo:finished: (finished callback invoked).
3. Same-city/top delay: floating H5 covered nearby (topVC not nearby -> bar/entry hidden) + city tab source. Block BDNewFindListViewController p_sameCityShow, setLocalIndexTab early remove, dismiss event restores bar/entry. No periodic inspection.
Trio album-city-56: deb 678846 25219f76, dylib 739728 ee4af823, plist 76 8c97ffce. tag56=7 tag55=0.
Code Ai-TuTu albumcity56 49c2d1f4. Awaiting device.
