# BluedEnhancer / FakeGPS 关键资料抽取报告

> 只读逆向抽取，供 BluedHush 复刻工程使用。来源：老师（heis / icraze / fkj 等均为老师代号）的两个插件 dylib。
> 证据等级：DIRECT = 有反汇编 / ObjC 元数据 / 字符串直接证据；UNKNOWN = 未证实、不得猜补。
> 红线：本报告只含分析结果，两个 dylib 本体及内容绝不推任何公开仓库；不改 BluedHush 工程代码。

## §0 基线

| 文件 | 大小 | SHA-256 | 架构 | 包名 |
|---|---|---|---|---|
| BluedEnhancer-2.20.3-arm64e.dylib | 1,578,096 B | dad939551b24157b2295737c454ee228c159e499964ed389a994012b1b5c83f6 | arm64e | com.heis.bluedenhancer |
| FakeGPS.dylib | 160,947 B | aad0e39a15cf9f978e7684584ffc5984efcc3e3004f51543507554ca6c905ad1 | arm64e | com.icraze.gtatracker |

- BluedEnhancer：61 个自有类（全部 HeIs* 前缀），1,113 个实例方法 + 3 个类方法，2,420 个 selref，192 个 classref，29 个 superref，19 个 protocol，1,071 条 cstring，875 条 cfstring。代码已 strip（__text 无定义函数符号），但 symtab 保留 61 个 `_OBJC_CLASS_$_HeIs*` 定义符号。0 个 UNKNOWN selector、0 个 UNKNOWN types（自有方法）。
- FakeGPS：1 个自有类 MapViewController（UIViewController 子类），85 个实例方法，19 个 ivar，269 个 selref，38 个 classref，1 个 superref，8 个 protocol，31 条 cstring，27 条 cfstring。
- 两个 dylib 的 hook API 只有 `_MSHookMessageEx`（另有 `_class_addMethod` / `_class_getInstanceMethod` 等辅助）；classref 只解析到系统框架类，hook 目标靠 `_objc_getClass` 字符串字面量传入，不走 classref。
- BluedEnhancer 含全部 5 个 BLUEDHOOK 标记（DIRECT，字符串表原样存在）：`BLUEDHOOK_IS_SNAPIMG`、`BLUED_HOOK_IS_RECALLED`、`BLUEDHOOK_IS_DESTROYED_VIDEO`、`BLUEDHOOK_IS_FLASHTXT`、`BLUEDHOOK_VIDEO_URL`（最后一个挨着 `HeIsNativeConvertedSnapVideo`）。BluedHush 只有其中 3 个（无 IS_RECALLED、无 VIDEO_URL）。
- 设置 key 全部 HeIs* 前缀，不用 switch_*；双向交叉为 0（BluedHush 无 HeIs、Enhancer 无 Hush）——独立代码库，只共享血缘标记与 hook 目标。
- 抽取工具：自写 Python 解析器（`enh-extract/macho_objc.py`，ObjC 元数据 + chained fixups 解码）与 hook 追踪器（`enh-extract/hook_track.py`，capstone 寄存器状态机），行为用 capstone 直接反汇编核对。工作目录：`~/workspace/goals/bluedhush/hidden_files/enh-extract/`。

## §1 BluedEnhancer 类清单

61 个自有类（按实例方法数降序）。superclass 来自 ObjC 元数据（DIRECT）。方法数 = 自有方法（不含继承）。

| 类 | 父类 | 实例方法 | 类方法 | ivar |
|---|---|---|---|---|
| HeIsSpyStationView | UIView | 91 | 0 | 28 |
| HeIsPhotoGalleryView | UIView | 73 | 0 | 25 |
| HeIsMapViewController | UIViewController | 73 | 0 | 21 |
| HeIsIdentifyBrowser | UIViewController | 70 | 0 | 21 |
| HeIsHistorySnapOverlay | UIView | 56 | 0 | 18 |
| HeIsFlipAvatarPage | UIView | 54 | 0 | 18 |
| HeIsFlipProfileView | UIView | 39 | 0 | 16 |
| HeIsTrackSheetVC | UIViewController | 34 | 0 | 23 |
| HeIsSettingsViewController | UITableViewController | 32 | 0 | 12 |
| HeIsNearbyOnlineUIState | NSObject | 29 | 0 | 14 |
| HeIsTrackHelper | NSObject | 29 | 0 | 9 |
| HeIsIcebreakerBar | UIView | 26 | 0 | 8 |
| HeIsGalleryUserCell | UITableViewCell | 26 | 0 | 9 |
| HeIsHeaderBadgeRowState | NSObject | 25 | 0 | 12 |
| HeIsAlbumViewerController | NSObject | 23 | 0 | 6 |
| HeIsNearbyOnlinePrefetchPolicy | NSObject | 22 | 0 | 9 |
| HeIsIdentifyTransport | NSObject | 21 | 0 | 7 |
| HeIsProfileNoteBar | UIView | 20 | 0 | 5 |
| HeIsFlipPhotoCarousel | NSObject | 20 | 0 | 7 |
| HeIsTextBubbleState | NSObject | 17 | 0 | 8 |
| HeIsNoteBar | UIView | 15 | 0 | 4 |
| HeIsSpyGestureDelegate | NSObject | 14 | 0 | 3 |
| HeIsCardAlbumStripView | UIView | 14 | 0 | 4 |
| HeIsGalleryUserEntry | NSObject | 13 | 0 | 6 |
| HeIsNearbyOnlineProjection | NSObject | 13 | 0 | 4 |
| HeIsWeChatAvatarLayerState | NSObject | 13 | 0 | 6 |
| HeIsFloatingController | UIViewController | 13 | 0 | 3 |
| HeIsTrackEntry | NSObject | 12 | 0 | 2 |
| HeIsIdentifyInputGuard | NSObject | 12 | 0 | 4 |
| HeIsNearbyColumnState | NSObject | 11 | 0 | 5 |
| HeIsSpyBackupHandler | NSObject | 11 | 0 | 3 |
| HeIsChatBackupPickerDelegate | NSObject | 11 | 0 | 3 |
| HeIsTextInputAlert | NSObject | 10 | 0 | 2 |
| HeIsAlbumStripView | UIView | 10 | 0 | 3 |
| HeIsGlobalAuthCard | UIViewController | 10 | 0 | 4 |
| HeIsLocationQuery | NSObject | 10 | 0 | 4 |
| HeIsDistanceLocationSource | NSObject | 10 | 1 | 3 |
| HeIsAlbumViewerPanDelegate | NSObject | 9 | 0 | 2 |
| HeIsWeChatAvatarState | NSObject | 9 | 0 | 4 |
| HeIsProfileNoteTarget | NSObject | 8 | 0 | 2 |
| HeIsIdentifySource | NSObject | 8 | 1 | 3 |
| HeIsSnapMediaCell | UICollectionViewCell | 7 | 0 | 2 |
| HeIsSettingsSwitchCell | UITableViewCell | 6 | 0 | 2 |
| HeIsNotePlacementsCell | UITableViewCell | 6 | 0 | 1 |
| HeIsIPLocationOptionsCell | UITableViewCell | 6 | 0 | 1 |
| HeIsIdentifySelection | NSObject | 6 | 0 | 2 |
| HeIsSnapPreviewController | QLPreviewController | 5 | 0 | 1 |
| HeIsFlipPhotoProgress | UIView | 5 | 0 | 2 |
| HeIsSettingsNavigationCell | UITableViewCell | 5 | 0 | 0 |
| HeIsFloatingManager | NSObject | 5 | 1 | 1 |
| HeIsSpyProfileAddTarget | NSObject | 5 | 0 | 1 |
| HeIsProfileDeleteVisitorTarget | NSObject | 5 | 0 | 1 |
| HeIsChatAlbumActionTarget | NSObject | 4 | 0 | 1 |
| HeIsNearbyOnlineTabButton | UIButton | 4 | 0 | 1 |
| HeIsGallerySearchTarget | NSObject | 4 | 0 | 1 |
| HeIsGallerySortTarget | NSObject | 4 | 0 | 1 |
| HeIsFlipTitleTarget | NSObject | 4 | 0 | 1 |
| HeIsSaveLongPressTarget | NSObject | 4 | 0 | 1 |
| HeIsNearbyColumnsChoiceCell | UITableViewCell | 4 | 0 | 1 |
| HeIsTapHelper | NSObject | 4 | 0 | 1 |
| HeIsFloatingWindow | UIWindow | 4 | 0 | 1 |

合计 1,113 个实例方法 + 3 个类方法（HeIsDistanceLocationSource `shared`、HeIsIdentifySource 1 个、HeIsFloatingManager `shared`）。另有动态分配的新类 **HeIsNearbyNativeColumnCell**（父类 BDNearbyGridCell，经 `_objc_allocateClassPair` 创建，见 §2 末尾），不在上面 61 个静态类之内。

### 1.1 重点类方法清单（DIRECT，元数据）

**HeIsSpyStationView（视奸站，91 方法）**：`initWithFrame:`、`selectTab:`、`HeIsSpyRefreshUserUID:`、`HeIsSpyFinishRefresh:`、`HeIsSpyRefreshNext`、`refreshSpyList`、`updateStatsLabel`、`HeIsSpyDisplayUsers`、`HeIsSpyRebuildSort`、`reloadSpyList`、`HeIsSpyUpdateSortChecks`、`HeIsSpySetSortExpanded:completion:`、`HeIsSpyToggleSortMenu`、`HeIsSpyToggleBackupMenu`、`HeIsSpyPickDistance:`、`HeIsSpySubmitUser`、`HeIsSpyToggleAddUserBar`、`spyAvatarTapped:`、`tableView:cellForRowAtIndexPath:` / `didSelectRowAtIndexPath:` / `trailingSwipeActionsConfigurationForRowAtIndexPath:` 等；属性：`refreshUsers`、`refreshSnapshot`、`refreshCursor`、`singleRefreshingUIDs`、`localRefreshRunning`、`localRefreshHeader`、`sortedSpyUsers`、`sortRows`、`sortChecks`、`addUserBar`、`uidField`、`statsLabel`、`backupMenuMode`。

**HeIsTrackHelper（定位追踪，29 方法）**：`init`、`syncGET:`、`updateMyServerLocationLat:lng:`、`fetchDynamicDistanceLat:lng:`、`HeIsTrackNearbyDistance:lng:`、`HeIsTrackBasicDistance:lng:`、`intersectionsForLat1:lng1:r1:lat2:lng2:r2:`（三边定位：两圆交点）、`heis_cancelledCheck`、`HeIsTrackRequest:method:body:`、`HeIsTrackSetTargetFolded:forTarget:`、`HeIsTrackFoldedTargetInfo`、`HeIsTrackReportExactLocation:lat:lng:`、`startWithMyLat:myLng:`、`runRecursiveWithLat:lng:dist:attempts:`、`finishSuccessLat:lng:dist:locked:`、`finishFail:`；属性：`uid`、`authorization`、`onProgress`、`onComplete`、`cancelled`、`physical`。

**HeIsTrackSheetVC（追踪面板，34 方法）**：`initWithTargetName:`、`buildPanel`、`applyPhaseAnimated:`、`rebuildBadge` / `rebuildContent` / `rebuildFooter`、`startCarousel` / `stopCarousel` / `tickCarousel`、`applyMapRegion`、`HeIsToggleTrackMapType:`、`teleportTapped`（传送到目标点）、`openMapTapped`、`openInMaps`、`finishSuccessLat:lng:dist:`、`finishFail:`、`cancelTapped`、`closeTapped`。

**HeIsTrackEntry（追踪入口，12 方法）**：`trackTapped:`、`startTrackWithUid:name:auth:lat:lng:hostVC:`、`fetchLocationWithCompletion:`、`locationManager:didUpdateLocations:` / `didFailWithError:` / `didChangeAuthorizationStatus:`、`presentVCForHeader:`。

**HeIsMapViewController（虚拟定位选址面板，73 方法）**：`viewDidLoad`、`setupConstraints`、`showPinAtCoordinate:animated:`、`closeButtonTapped:`、`mapTypeButtonTapped:`、`locationSwitchChanged:`、`handleLongPress:`（长按选点）、`formattedAddressFromPlacemark:`、`presentConfirmAlertWithAddress:`、`locateRealButtonTapped:`（定位到真实位置）、`geocodeAddress:`、`clearHistory`、`showHistory`、`refreshLocationLabel`、`searchBarSearchButtonClicked:` / `textDidChange:`、`locationManager:didUpdateLocations:`；属性：`locationSwitch`、`locationHistory`、`addressSuggestions`、`pin`、`didRestoreInitialPin`、`locatingReal`、`prevEnabled`。

**HeIsPhotoGalleryView（照片画廊，73 方法）**：`initWithFrame:`、`applyFilter`、`cancelSearch`、`toggleSearchBar`、`toggleSortMenu`、`pickSortNewest` / `pickSortOldest`、`applySortNewest:`、`sortEntries`、`toggleSortOrder`、`updateSortNewestFirst:`、`refreshFiltered`、`reloadData`、`removePhotoPathInMemory:uid:`；属性：`entries`、`filtered`、`keyword`、`thumbnails`、`sortNewestFirst`、`headerColor`。

**HeIsHistorySnapOverlay（闪照历史浮层，56 方法）**：`initWithTable:`、`preferencesChanged:`、`hitTest:withEvent:`、`clampedCenter:`、`saveDockPosition`、`updatePlacement`、`mediaSaved:`、`reloadMedia`、`closeGallery`、`beginButtonInteraction`、`collapseButton`、`scheduleButtonCollapse`、`tapped`、`panned:`、`drag`；属性：`mediaFiles`、`thumbnails`、`galleryPanel`、`galleryVisible`、`dockSide`、`collapsed`、`contextID`。

**HeIsIdentifyBrowser（识图浏览器，70 方法）**：`viewDidLoad`、`goBack`、`showError:`、`prepareUpload`、`selectedEngine` / `engineHome` / `engineChanged`、`pollProvider:attempt:`、`startProviderUpload`、`beginBrowserUpload`、`startNativeUpload`、`useMobileResults`、`shouldUseMobileURL:`；属性：`webView`、`transport`、`source`、`uploadPageURL`、`imageWidth` / `imageHeight`。

**HeIsSettingsViewController（设置面板，32 方法）**：`init`、`viewDidLoad`、`heIsCategoryOverview`、`heGoBack`、`heOpenTelegram`、`tableView:cellForRowAtIndexPath:` / `didSelectRowAtIndexPath:`、`nearbyColumnSelectionChanged:`、`switchToggled:`、`HeIsSetTrackSwitch:on:`、`applySearchFilter:`、`heis_showTrackAuthAlertForSwitch:key:`、`heis_showGlobalAuthAlertForSwitch:key:`、`heSearchTextChanged:`。

**HeIsDistanceLocationSource（距离定位源，10 实例 + 1 类方法 `shared`）**：`requestFreshLocation`、`locationManager:didUpdateLocations:` / `didFailWithError:`；属性：`manager`、`latest`、`lastRequest`。

**HeIsNearbyOnlineProjection（身边在线投影，13 方法）**：`restore:`、`begin:`、`finish:active:columns:predicate:`、`apply:active:columns:predicate:`、`fullList` / `fullGrid` / `projected`、`updateDepth`。

**HeIsNearbyOnlinePrefetchPolicy（身边预取策略，22 方法）**：`needsMore:consumed:`、`reserveAt:available:consumed:offset:sourceCount:hasMore:fetching:`、`completeAt:offset:sourceCount:success:`、`cancel`；属性：`watermark`、`generation`、`requestSerial`、`baselineOffset` / `baselineCount`、`inFlight`、`blockedUntil`。

**HeIsSpyBackupHandler（视奸备份，11 方法）**：`finish`、`showMessage:`、`documentPickerWasCancelled:`、`documentPicker:didPickDocumentsAtURLs:`；属性：`station`、`temporaryDirectory`、`restoring`。

**HeIsFloatingManager（悬浮窗管理，5 实例 + 1 类方法 `shared`）**：`changed:`、`refresh`、`windows`。

**HeIsFloatingController / HeIsFloatingWindow**：悬浮设置入口（UIViewController / UIWindow 子类）。

其余类（HeIsFlip*、HeIsNote*、HeIsProfile*、HeIsAlbum*、HeIsGallery*、HeIsIdentify*、HeIsWeChatAvatar*、HeIsIPLocation*、HeIsSpyGestureDelegate、HeIsTapHelper、HeIsGlobalAuthCard、HeIsSnap*、HeIsLocationQuery、HeIsChatBackupPickerDelegate 等）的方法数见上表；逐方法清单在 `enh-extract/enh-objc.json` 中可查（DIRECT）。

### 1.2 HeIs* 设置 key 全表（117 个，DIRECT）

cstrings 与 cfstrings 两份来源集合完全一致（117/117）。带 `Enabled` 后缀的是功能开关；其余为状态/缓存/配置。

HeIsBypassVertifyEnabled、HeIsChatHeaderInfoEnabled、HeIsChatQuickAlbumEnabled、HeIsChatQuickPhraseEnabled、HeIsChatQuickPhrasePool、HeIsDefaultsResetV2、HeIsDisablePluginDetectEnabled、HeIsEmptyAdCell、HeIsEnhanceProfileEnabled、HeIsFlashTextToNormalEnabled、HeIsFlipModeEnabled、HeIsFlipPlaceholderPage、HeIsFloatingSettingsEnabled、HeIsFloatingSettingsPosition、HeIsGlobalAuthorized、HeIsGlobalUserName、HeIsGridColumnChoiceHorizontal、HeIsHistoryButtonDockPosition、HeIsIPLocationComponents、HeIsIPLocationOptions、HeIsIPLocationOptionsChanged、HeIsIdentify、HeIsIdentify-、HeIsLens-、HeIsListRoleTagEnabled、HeIsLocalVIPEnabled、HeIsMapAvatarClearEnabled、HeIsMapAvatarHDMap、HeIsMapAvatarHDReady、HeIsNativeConvertedSnapVideo、HeIsNearbyAlbumEnabled、HeIsNearbyColumns、HeIsNearbyColumnsEnabled、HeIsNearbyOnlineCapsuleSlide、HeIsNearbyOnlineEnabled、HeIsNoCallHeaderEnabled、HeIsNoChatBigEmojiEnabled、HeIsNoChatSafeTipEnabled、HeIsNoChatScreenshotLimitEnabled、HeIsNoFloatingAdEnabled、HeIsNoFollowCardEnabled、HeIsNoHeartProgressEnabled、HeIsNoLiveRecommendEnabled、HeIsNoMatchEmojiBarEnabled、HeIsNoMsgSafetyTipEnabled、HeIsNoNearbyBannerEnabled、HeIsNoPassByTipEnabled、HeIsNoPullRefreshAdEnabled、HeIsNoRecallEnabled、HeIsNoRegionTabEnabled、HeIsNoSceneMatchEnabled、HeIsNoSensitivePhotoAlertEnabled、HeIsNoSuperCallBannerEnabled、HeIsNoTabDiscoverEnabled、HeIsNoTabLiveEnabled、HeIsNoWatermarkEnabled、HeIsNoWelcomeH5PopEnabled、HeIsNoteGlobalTags、HeIsNotePlacementsCell、HeIsNoteSelectedPerUID、HeIsPhotoGalleryEnabled、HeIsPhotoGallerySortNewestFirst、HeIsPhotoIdentifyEnabled、HeIsPrivacyAlbumEnabled、HeIsPrivacyGlobalPeepValue、HeIsPrivacyScreenshotValue、HeIsProfileBadge.、HeIsProfileBadge.Age、HeIsProfileBadge.Album、HeIsProfileNoteEnabled、HeIsProfileNoteGlobalTags、HeIsProfileNoteSelectedPerUID、HeIsQuickNoteChatPlacement、HeIsQuickNoteEnabled、HeIsQuickNoteProfilePlacement、HeIsRealDistanceReady、HeIsRemoveAllAdsEnabled、HeIsRemoveHealthServiceCardEnabled、HeIsRemoveLiveServiceCardEnabled、HeIsRemoveMineBannerEnabled、HeIsRemoveMineServiceCardEnabled、HeIsRemoveMineVipEntryEnabled、HeIsRemoveMineWalletEnabled、HeIsRemoveNearbyLiveEnabled、HeIsRemoveOtherServiceCardEnabled、HeIsRoleFilterEnabled、HeIsSettingsCategory、HeIsSettingsSwitchCell、HeIsShowHistorySnapEnabled、HeIsShowRealDistanceEnabled、HeIsShowRealIPLocationEnabled、HeIsShowRealOnlineEnabled、HeIsSnap、HeIsSnapImgToNormalEnabled、HeIsSnapSavedNotification、HeIsSnapVideoToNormalEnabled、HeIsSpoofBundleVideoEnabled、HeIsSpyDistanceDescending、HeIsSpyGeoCache、HeIsSpyLastRefresh、HeIsSpyStationEnabled、HeIsSpyTrackedUsers、HeIsSpyUserCell、HeIsTrackActivated、HeIsTrackPhysicalEnabled、HeIsTrackPin、HeIsTrackUserEnabled、HeIsUnblockAlbumSaveEnabled、HeIsUnlockVisitDeleteEnabled、HeIsUnlockVisitorEnabled、HeIsUnverifiedPhotoIds、HeIsVertifiedPhotoIds、HeIsViewBlockedProfileEnabled、HeIsVirtualLocationEnabled、HeIsWeChatTextBubbleEnabled。

另注意：定位欺骗还共用三枚非 HeIs 前缀 key（DIRECT，与 FakeGPS.dylib 完全相同）：`LocationSpoofingEnabled`、`latitude`、`longitude`，以及海拔方向的 `AltitudeSpoofingEnabled`、`altitude`、`LocationHistory`。这三枚 key 在 Enhancer 的 cstrings/cfstrings 里同样存在。

## §2 BluedEnhancer hook 目标清单

共 **485 条 `_MSHookMessageEx`**（实例方法 383 条 + 类方法 102 条，全部解析成功）+ **13 条 `_class_addMethod`**（新方法注入，无 orig）。172 个不同被 hook 类。
hook 目标类型（types）一栏为 UNKNOWN：本机无宿主 Blued 7.50.3 脱壳二进制的 ObjC 元数据（`objc_meta.txt`），无法逐条恢复宿主方法签名；不得猜填。
replacement 行为只写已反汇编核对过的条目，其余一律记「未分析（仅登记）」，不得把「可能」写成「已证实」。

### 2.1 `_MSHookMessageEx`（485 条）

| # | 类 | 方法 | 实例/类方法 | replacement | orig slot | 行为（已证实才写） |
|---|---|---|---|---|---|---|
| 1 | ABUBaiduSplashAdapter | `loadSplashAdWithSlotID:andParameter:` | 实例方法 | 0x6ffd8 | 0x173618 | 未分析（仅登记） |
| 2 | ABUCsjSplashAdapter | `loadSplashAdWithSlotID:andParameter:` | 实例方法 | 0x6feb4 | 0x173610 | 未分析（仅登记） |
| 3 | ABUKsSplashAdapter | `loadSplashAdWithSlotID:andParameter:` | 实例方法 | 0x6fd90 | 0x173608 | 未分析（仅登记） |
| 4 | ABUNativeAdsManager | `loadAdData` | 实例方法 | 0x6ecec | 0x173508 | 未分析（仅登记） |
| 5 | ABUNativeAdsManager | `loadAdDataWithCount:` | 实例方法 | 0x6ed58 | 0x173510 | 未分析（仅登记） |
| 6 | ABUSplashAd | `preloadAdWithType:` | 实例方法 | 0x6fd20 | 0x173600 | 未分析（仅登记） |
| 7 | ABUSplashAdLoader | `loadMediaAdWithAdapter:mediaSlotConfig:params:` | 实例方法 | 0x6fbd4 | 0x1735f8 | 未分析（仅登记） |
| 8 | AppDelegateModel | `isCanShowSplashForColdLaunch` | 实例方法 | 0x6f424 | 0x173580 | 未分析（仅登记） |
| 9 | AppDelegateModel | `isCanShowSplashForHotLaunch` | 实例方法 | 0x6f480 | 0x173588 | 未分析（仅登记） |
| 10 | AppDelegateModel | `isNeedShowSplashAd` | 实例方法 | 0x6f3c8 | 0x173578 | 见 §3.6：返回 NO（0） |
| 11 | AppDelegateModel | `p_p_getSplashAdvertisementForColdLaunch` | 实例方法 | 0x6f4dc | 0x173590 | 未分析（仅登记） |
| 12 | AppDelegateModel | `p_splashAdsDealFinish` | 实例方法 | 0x6f588 | 0x173598 | 未分析（仅登记） |
| 13 | AppGlobalVariable | `legal_comply` | 实例方法 | 0x69ecc | 0x1731b8 | 未分析（仅登记） |
| 14 | AppGlobalVariable | `legal_comply_album` | 实例方法 | 0x69f28 | 0x1731c0 | 未分析（仅登记） |
| 15 | BDAnimatedImageView | `setImage:` | 实例方法 | 0x6b6ec | 0x173310 | 未分析（仅登记） |
| 16 | BDAvatarSurroundingModel | `avatar` | 实例方法 | 0x72884 | 0x173768 | 未分析（仅登记） |
| 17 | BDAvatarSurroundingModel | `avatar_is_fuzzy` | 实例方法 | 0x72aa4 | 0x173778 | 未分析（仅登记） |
| 18 | BDAvatarSurroundingModel | `is_unlock` | 实例方法 | 0x72b5c | 0x173788 | 未分析（仅登记） |
| 19 | BDAvatarSurroundingModel | `needBlur` | 实例方法 | 0x72a48 | 0x173770 | 未分析（仅登记） |
| 20 | BDAvatarSurroundingModel | `outOfDistance` | 实例方法 | 0x72b00 | 0x173780 | 未分析（仅登记） |
| 21 | BDBlurredLabel | `blurRadius` | 实例方法 | 0x864b0 | 0x173f20 | 未分析（仅登记） |
| 22 | BDBlurredLabel | `isBlurringForDesc` | 实例方法 | 0x86640 | 0x173f40 | 未分析（仅登记） |
| 23 | BDBlurredLabel | `isBlurringForName` | 实例方法 | 0x86574 | 0x173f30 | 未分析（仅登记） |
| 24 | BDBlurredLabel | `setBlurRadius:` | 实例方法 | 0x8650c | 0x173f28 | 未分析（仅登记） |
| 25 | BDBlurredLabel | `setIsBlurringForDesc:` | 实例方法 | 0x866a4 | 0x173f48 | 未分析（仅登记） |
| 26 | BDBlurredLabel | `setIsBlurringForName:` | 实例方法 | 0x865d8 | 0x173f38 | 未分析（仅登记） |
| 27 | BDCLLoginViewController | `viewDidLayoutSubviews` | 实例方法 | 0x82ff8 | 0x173da0 | 未分析（仅登记） |
| 28 | BDCLLoginViewController | `viewWillAppear:` | 实例方法 | 0x82f00 | 0x173d98 | 未分析（仅登记） |
| 29 | BDChatBasicCell | `layoutSubviews` | 实例方法 | 0x834dc | 0x173de0 | 未分析（仅登记） |
| 30 | BDChatBasicCell | `prepareForReuse` | 实例方法 | 0x844d4 | 0x173df8 | 未分析（仅登记） |
| 31 | BDChatBasicCell | `setLimitMessageState` | 实例方法 | 0x83220 | 0x173dd8 | 未分析（仅登记） |
| 32 | BDChatBasicCell | `setupData` | 实例方法 | 0x83ce0 | 0x173de8 | 未分析（仅登记） |
| 33 | BDChatBasicCell | `tipsHeight` | 实例方法 | 0x84478 | 0x173df0 | 未分析（仅登记） |
| 34 | BDChatHeartSoulmateCell | `layoutSubviews` | 实例方法 | 0x82244 | 0x173cf0 | 未分析（仅登记） |
| 35 | BDChatImageCell | `p_setupSafetyTipView:` | 实例方法 | 0x84e10 | 0x173e38 | 未分析（仅登记） |
| 36 | BDChatProtectionManager | `is_prohibit_chat_screenshot` | 实例方法 | 0x85a90 | 0x173ec8 | 未分析（仅登记） |
| 37 | BDChatProtectionModel | `is_prohibit_chat_screenshot` | 实例方法 | 0x6d7dc | 0x173410 | 未分析（仅登记） |
| 38 | BDChatSafeTipCell | `layoutSubviews` | 实例方法 | 0x6bb24 | 0x173340 | 未分析（仅登记） |
| 39 | BDChatSafeTipCell | `systemLayoutSizeFittingSize:` | 实例方法 | 0x6ba10 | 0x173330 | 未分析（仅登记） |
| 40 | BDChatSafeTipCell | `systemLayoutSizeFittingSize:withHorizontalFittingPriority:verticalFittingPriority:` | 实例方法 | 0x6ba8c | 0x173338 | 未分析（仅登记） |
| 41 | BDChatTextAndFaceCell | `layoutSubviews` | 实例方法 | 0x84c74 | 0x173e18 | 未分析（仅登记） |
| 42 | BDChatTextAndFaceCell | `p_setupSafetyTipView:showTranslation:translationgState:` | 实例方法 | 0x84d84 | 0x173e30 | 未分析（仅登记） |
| 43 | BDChatTextAndFaceCell | `prepareForReuse` | 实例方法 | 0x84cb4 | 0x173e20 | 未分析（仅登记） |
| 44 | BDChatTextAndFaceCell | `setupData` | 实例方法 | 0x84c24 | 0x173e10 | 未分析（仅登记） |
| 45 | BDChatTextAndFaceCell | `traitCollectionDidChange:` | 实例方法 | 0x84cfc | 0x173e28 | 未分析（仅登记） |
| 46 | BDChatVideoCell | `goToLook` | 实例方法 | 0x82d48 | 0x173d90 | 未分析（仅登记） |
| 47 | BDChatVideoCell | `playBtnTapped` | 实例方法 | 0x82b90 | 0x173d88 | 未分析（仅登记） |
| 48 | BDDestoryChatCell | `p_setupSafetyTipView:` | 实例方法 | 0x84e80 | 0x173e40 | 未分析（仅登记） |
| 49 | BDEmotionChatCell | `prepareForReuse` | 实例方法 | 0x6b644 | 0x173308 | 未分析（仅登记） |
| 50 | BDEmotionChatCell | `setupData` | 实例方法 | 0x6b59c | 0x173300 | 未分析（仅登记） |
| 51 | BDGDTSplashAdManager | `showGDTSplash` | 实例方法 | 0x6f9d4 | 0x1735e8 | 未分析（仅登记） |
| 52 | BDGlobalConfig | `ban_applestore_review` | 实例方法 | 0x69d5c | 0x173198 | 未分析（仅登记） |
| 53 | BDGlobalConfig | `legal_comply` | 实例方法 | 0x69db8 | 0x1731a0 | 未分析（仅登记） |
| 54 | BDGlobalConfig | `legal_comply_album` | 实例方法 | 0x69e14 | 0x1731a8 | 未分析（仅登记） |
| 55 | BDGlobalConfig | `vip_type` | 实例方法 | 0x69e70 | 0x1731b0 | 未分析（仅登记） |
| 56 | BDHomeDynamicController | `fromSourse` | 实例方法 | 0x857b0 | 0x173e98 | 未分析（仅登记） |
| 57 | BDHomePageHeaderView | `getCellHeightWithUserInfo:` | 类方法 | 0x7ee1c | 0x173be0 | 未分析（仅登记） |
| 58 | BDHomePageHeaderView | `layoutSubviews` | 实例方法 | 0x7c0c0 | 0x173bd8 | 未分析（仅登记） |
| 59 | BDHomePageHeaderView | `p_updateTimeDistanceShadowInfo` | 实例方法 | 0x7f260 | 0x173bf0 | 未分析（仅登记） |
| 60 | BDHomePageHeaderView | `updateWithUserInfo:isCacheData:` | 实例方法 | 0x7f044 | 0x173be8 | 未分析（仅登记） |
| 61 | BDHomeTransparentNavView | `layoutSubviews` | 实例方法 | 0x893e4 | 0x174058 | 未分析（仅登记） |
| 62 | BDHomeTransparentNavView | `noTraceButtonClick:` | 实例方法 | 0x89354 | 0x174050 | 未分析（仅登记） |
| 63 | BDHomeTransparentNavView | `onTracelessButton:` | 实例方法 | 0x892c4 | 0x174048 | 未分析（仅登记） |
| 64 | BDHomeTransparentNavView | `updateAlphaWithOffset:withInfo:withIsSelf:` | 实例方法 | 0x890ec | 0x174040 | 未分析（仅登记） |
| 65 | BDHomeViewController | `fromSourse` | 实例方法 | 0x78670 | 0x173978 | 未分析（仅登记） |
| 66 | BDHomeViewController | `isBlockMe` | 实例方法 | 0x785a8 | 0x173968 | 未分析（仅登记） |
| 67 | BDHomeViewController | `isBothBlock` | 实例方法 | 0x7860c | 0x173970 | 未分析（仅登记） |
| 68 | BDHomeViewController | `p_presentFollowSomeoneSecretlyVCWithType:` | 实例方法 | 0x7853c | 0x173960 | 未分析（仅登记） |
| 69 | BDHomeViewController | `p_scheduleFollowSomeoneSecretlyVC` | 实例方法 | 0x784e4 | 0x173958 | 未分析（仅登记） |
| 70 | BDHomeViewController | `scrollViewDidScroll:` | 实例方法 | 0x78748 | 0x173980 | 未分析（仅登记） |
| 71 | BDIndexPageCoversManager | `p_showFloatingLayerAds:image:finished:` | 实例方法 | 0x78218 | 0x173938 | 未分析（仅登记） |
| 72 | BDIndexPageCoversManager | `showFloatingLayerAfterNearbyPageShown` | 实例方法 | 0x781bc | 0x173930 | 未分析（仅登记） |
| 73 | BDJailbreakChecker | `amIJailBroken` | 类方法 | 0x7a124 | 0x1739b0 | 见 §3.7：返回 NO（0） |
| 74 | BDJailbreakChecker | `amIRunInEmulator` | 类方法 | 0x7a180 | 0x1739b8 | 未分析（仅登记） |
| 75 | BDJailbreakChecker | `canOpenURLFromList:` | 类方法 | 0x7a1dc | 0x1739c0 | 未分析（仅登记） |
| 76 | BDJailbreakChecker | `checkDYLD` | 类方法 | 0x7a260 | 0x1739c8 | 未分析（仅登记） |
| 77 | BDJailbreakChecker | `checkExistenceOfSuspiciousFiles` | 类方法 | 0x7a2bc | 0x1739d0 | 未分析（仅登记） |
| 78 | BDJailbreakChecker | `checkFork` | 类方法 | 0x7a318 | 0x1739d8 | 未分析（仅登记） |
| 79 | BDJailbreakChecker | `checkForkWithCompletion:` | 类方法 | 0x7a374 | 0x1739e0 | 未分析（仅登记） |
| 80 | BDJailbreakChecker | `checkRestrictedDirectoriesWriteable` | 类方法 | 0x7a410 | 0x1739e8 | 未分析（仅登记） |
| 81 | BDJailbreakChecker | `checkSuspiciousFilesCanBeOpened` | 类方法 | 0x7a46c | 0x1739f0 | 未分析（仅登记） |
| 82 | BDJailbreakChecker | `checkSymbolicLinks` | 类方法 | 0x7a4c8 | 0x1739f8 | 未分析（仅登记） |
| 83 | BDJailbreakChecker | `checkURLSchemes` | 类方法 | 0x7a524 | 0x173a00 | 未分析（仅登记） |
| 84 | BDJailbreakChecker | `emulatorCheckCompile` | 类方法 | 0x7a580 | 0x173a08 | 未分析（仅登记） |
| 85 | BDJailbreakChecker | `emulatorCheckRuntime` | 类方法 | 0x7a5dc | 0x173a10 | 未分析（仅登记） |
| 86 | BDJailbreakChecker | `performChecks` | 类方法 | 0x7a638 | 0x173a18 | 未分析（仅登记） |
| 87 | BDKSSplashAdManager | `showKSSplash` | 实例方法 | 0x6fad4 | 0x1735f0 | 未分析（仅登记） |
| 88 | BDMapBlurBaseView | `applyBlurAlpha:` | 实例方法 | 0x736e4 | 0x1737d8 | 未分析（仅登记） |
| 89 | BDMapBlurBaseView | `applyBlurRadius:` | 实例方法 | 0x73744 | 0x1737e0 | 未分析（仅登记） |
| 90 | BDMessageRecentSendPhotoModel | `isPorn` | 实例方法 | 0x6d988 | 0x173428 | 未分析（仅登记） |
| 91 | BDMessageRecentSendPhotoModel | `vertifyStatus` | 实例方法 | 0x6da30 | 0x173430 | 未分析（仅登记） |
| 92 | BDMessageTableView | `didMoveToSuperview` | 实例方法 | 0x6c5e0 | 0x1733d8 | 未分析（仅登记） |
| 93 | BDMessageTableView | `didMoveToWindow` | 实例方法 | 0x6c5a0 | 0x1733d0 | 未分析（仅登记） |
| 94 | BDMessageTableView | `layoutSubviews` | 实例方法 | 0x6c560 | 0x1733c8 | 未分析（仅登记） |
| 95 | BDMessageTableView | `setHidden:` | 实例方法 | 0x6c620 | 0x1733e0 | 未分析（仅登记） |
| 96 | BDMessageViewController | `is_prohibit_chat_screenshot` | 实例方法 | 0x6d780 | 0x173408 | 未分析（仅登记） |
| 97 | BDMessageViewController | `keyboardInsertMessage:` | 实例方法 | 0x8a77c | 0x174068 | 未分析（仅登记） |
| 98 | BDMessageViewController | `longPressed:` | 实例方法 | 0x8a834 | 0x174070 | 未分析（仅登记） |
| 99 | BDMessageViewController | `setMessages:` | 实例方法 | 0x6d1d0 | 0x173400 | 未分析（仅登记） |
| 100 | BDMessageViewController | `setTitleView:` | 实例方法 | 0x6c6a0 | 0x1733f0 | 未分析（仅登记） |
| 101 | BDMessageViewController | `viewDidAppear:` | 实例方法 | 0x6d190 | 0x1733f8 | 未分析（仅登记） |
| 102 | BDMessageViewController | `viewDidLayoutSubviews` | 实例方法 | 0x6c660 | 0x1733e8 | 未分析（仅登记） |
| 103 | BDMineHeaderView3 | `layoutSubviews` | 实例方法 | 0x877d0 | 0x173ff0 | 未分析（仅登记） |
| 104 | BDMineHeaderView3 | `updateVipCard` | 实例方法 | 0x8774c | 0x173fe8 | 未分析（仅登记） |
| 105 | BDMineHeaderView3 | `updateVipCardHidden:` | 实例方法 | 0x876f4 | 0x173fe0 | 未分析（仅登记） |
| 106 | BDMineHeaderView3 | `vipCardHeight` | 类方法 | 0x8763c | 0x173fd0 | 未分析（仅登记） |
| 107 | BDMineHeaderView3 | `vipCardHeight` | 实例方法 | 0x87698 | 0x173fd8 | 未分析（仅登记） |
| 108 | BDMineTransNavView | `layoutSubviews` | 实例方法 | 0x88b2c | 0x174038 | 未分析（仅登记） |
| 109 | BDMineViewController | `collectionView:cellForItemAtIndexPath:` | 实例方法 | 0x88994 | 0x174030 | 未分析（仅登记） |
| 110 | BDMineViewController | `collectionView:numberOfItemsInSection:` | 实例方法 | 0x888cc | 0x174028 | 未分析（仅登记） |
| 111 | BDMineViewController2 | `collectionView:cellForItemAtIndexPath:` | 实例方法 | 0x87a54 | 0x174008 | 未分析（仅登记） |
| 112 | BDMineViewController2 | `collectionView:layout:sizeForItemAtIndexPath:` | 实例方法 | 0x8788c | 0x173ff8 | 未分析（仅登记） |
| 113 | BDMineViewController2 | `collectionView:numberOfItemsInSection:` | 实例方法 | 0x8798c | 0x174000 | 未分析（仅登记） |
| 114 | BDMineViewController3 | `collectionView:cellForItemAtIndexPath:` | 实例方法 | 0x88724 | 0x174020 | 未分析（仅登记） |
| 115 | BDMineViewController3 | `collectionView:layout:sizeForItemAtIndexPath:` | 实例方法 | 0x8855c | 0x174010 | 未分析（仅登记） |
| 116 | BDMineViewController3 | `collectionView:numberOfItemsInSection:` | 实例方法 | 0x8865c | 0x174018 | 未分析（仅登记） |
| 117 | BDNearbyAdvertisementCell | `getBannerHeight` | 类方法 | 0x6ea14 | 0x1734d8 | 未分析（仅登记） |
| 118 | BDNearbyAdvertisementCell | `getCellHeightWithStyle:index:` | 类方法 | 0x6e99c | 0x1734d0 | 未分析（仅登记） |
| 119 | BDNearbyBViewController | `didClickNavigationItem:atIndex:` | 实例方法 | 0x72540 | 0x173750 | 未分析（仅登记） |
| 120 | BDNearbyBViewController | `viewDidAppear:` | 实例方法 | 0x724b8 | 0x173740 | 未分析（仅登记） |
| 121 | BDNearbyBViewController | `viewDidLayoutSubviews` | 实例方法 | 0x72500 | 0x173748 | 未分析（仅登记） |
| 122 | BDNearbyBViewController | `viewWillAppear:` | 实例方法 | 0x72470 | 0x173738 | 未分析（仅登记） |
| 123 | BDNearbyBannerCell | `awakeFromNib` | 实例方法 | 0x6ae38 | 0x173288 | 未分析（仅登记） |
| 124 | BDNearbyBannerCell | `cellHeight` | 类方法 | 0x6addc | 0x173280 | 未分析（仅登记） |
| 125 | BDNearbyBannerCell | `initWithStyle:reuseIdentifier:` | 实例方法 | 0x6aea8 | 0x173290 | 未分析（仅登记） |
| 126 | BDNearbyDataAdapter | `insertBigMapAndOperationWithModel:originalAd:adBanner:sortType:isRefresh:` | 实例方法 | 0x707d4 | 0x173660 | 未分析（仅登记） |
| 127 | BDNearbyDataAdapter | `setAdmsArray:` | 实例方法 | 0x706d4 | 0x173650 | 未分析（仅登记） |
| 128 | BDNearbyDataAdapter | `setOriginUserAdsArray:` | 实例方法 | 0x70754 | 0x173658 | 未分析（仅登记） |
| 129 | BDNearbyFloatingLayerModel | `setHasShown:` | 实例方法 | 0x78164 | 0x173928 | 未分析（仅登记） |
| 130 | BDNearbyFloatingLayerView | `didMoveToSuperview` | 实例方法 | 0x7831c | 0x173940 | 未分析（仅登记） |
| 131 | BDNearbyListCardCell | `layoutSubviews` | 实例方法 | 0x74ffc | 0x173858 | 未分析（仅登记） |
| 132 | BDNearbyListCardCell | `prepareForReuse` | 实例方法 | 0x75270 | 0x173860 | 未分析（仅登记） |
| 133 | BDNearbyListCardCell | `setUser:` | 实例方法 | 0x74f5c | 0x173850 | 未分析（仅登记） |
| 134 | BDNearbyListPopForH5View | `showPopWithUrl:handler:` | 类方法 | 0x7838c | 0x173948 | 未分析（仅登记） |
| 135 | BDNearbyListPopForH5View | `showPopWithUrl:type:handler:` | 类方法 | 0x78430 | 0x173950 | 未分析（仅登记） |
| 136 | BDNearbyListPublicUserInfoView | `currentBodyTypeName` | 实例方法 | 0x78b34 | 0x173988 | 未分析（仅登记） |
| 137 | BDNearbyListTableViewCell | `layoutSubviews` | 实例方法 | 0x74154 | 0x173840 | 未分析（仅登记） |
| 138 | BDNearbyListTableViewCell | `prepareForReuse` | 实例方法 | 0x7471c | 0x173848 | 未分析（仅登记） |
| 139 | BDNearbyListTableViewCell | `setUser:` | 实例方法 | 0x740b4 | 0x173838 | 未分析（仅登记） |
| 140 | BDNearbyMakeFriendGDTSelfExpressNativeAdTableViewCell | `startLoadWithAdModel:originModel:containVC:isNeedRefresh:` | 实例方法 | 0x6e504 | 0x1734a0 | 未分析（仅登记） |
| 141 | BDNearbyMakeFriendKSSelfExpressNativeAdTableViewCell | `startLoadWithAdModel:originModel:containVC:isNeedRefresh:` | 实例方法 | 0x6e5dc | 0x1734a8 | 未分析（仅登记） |
| 142 | BDNearbyMakeFriendKSTemplateExpressBannerAdTableViewCell | `startLoadWithAdModel:originModel:containVC:isNeedRefresh:` | 实例方法 | 0x6e78c | 0x1734b8 | 未分析（仅登记） |
| 143 | BDNearbyMakeFriendPangleSelfExpressFeedAdTableViewCell | `startLoadWithAdModel:originModel:containVC:isNeedRefresh:` | 实例方法 | 0x6e6b4 | 0x1734b0 | 未分析（仅登记） |
| 144 | BDNearbyMakeFriendPangleTemplateExpressBannerAdTableViewCell | `startLoad:originModel:containVC:isNeedRefresh:` | 实例方法 | 0x6e864 | 0x1734c0 | 未分析（仅登记） |
| 145 | BDNearbyMakeFriendsController | `switchToSubpage:` | 实例方法 | 0x70b58 | 0x173690 | 未分析（仅登记） |
| 146 | BDNearbyMakeFriendsSubPageController | `didLogout` | 实例方法 | 0x75ccc | 0x1738b0 | 未分析（仅登记） |
| 147 | BDNearbyMakeFriendsSubPageController | `scrollViewDidScroll:` | 实例方法 | 0x75bd8 | 0x1738a0 | 未分析（仅登记） |
| 148 | BDNearbyMakeFriendsSubPageController | `setCellStyle:` | 实例方法 | 0x764bc | 0x1738e8 | 未分析（仅登记） |
| 149 | BDNearbyMakeFriendsSubPageController | `setGridJsonArr:` | 实例方法 | 0x7688c | 0x1738f8 | 未分析（仅登记） |
| 150 | BDNearbyMakeFriendsSubPageController | `setListJsonArr:` | 实例方法 | 0x76668 | 0x1738f0 | 未分析（仅登记） |
| 151 | BDNearbyMakeFriendsSubPageController | `tableView:cellForRowAtIndexPath:` | 实例方法 | 0x76d98 | 0x173908 | 未分析（仅登记） |
| 152 | BDNearbyMakeFriendsSubPageController | `tableView:didEndDisplayingCell:forRowAtIndexPath:` | 实例方法 | 0x763b0 | 0x1738e0 | 未分析（仅登记） |
| 153 | BDNearbyMakeFriendsSubPageController | `tableView:didSelectRowAtIndexPath:` | 实例方法 | 0x7618c | 0x1738d0 | 未分析（仅登记） |
| 154 | BDNearbyMakeFriendsSubPageController | `tableView:heightForRowAtIndexPath:` | 实例方法 | 0x76ab0 | 0x173900 | 未分析（仅登记） |
| 155 | BDNearbyMakeFriendsSubPageController | `tableView:numberOfRowsInSection:` | 实例方法 | 0x75ec0 | 0x1738c8 | 未分析（仅登记） |
| 156 | BDNearbyMakeFriendsSubPageController | `tableView:willDisplayCell:forRowAtIndexPath:` | 实例方法 | 0x762a4 | 0x1738d8 | 未分析（仅登记） |
| 157 | BDNearbyMakeFriendsSubPageController | `viewDidAppear:` | 实例方法 | 0x75dfc | 0x1738b8 | 未分析（仅登记） |
| 158 | BDNearbyMakeFriendsSubPageController | `viewDidLoad` | 实例方法 | 0x75e44 | 0x1738c0 | 未分析（仅登记） |
| 159 | BDNearbyMakeFriendsSubPageController | `viewWillDisappear:` | 实例方法 | 0x75c58 | 0x1738a8 | 未分析（仅登记） |
| 160 | BDNearbyMakeFriendsSubPageManager | `deleteDataSource:from:` | 实例方法 | 0x704c0 | 0x173638 | 未分析（仅登记） |
| 161 | BDNearbyMakeFriendsSubPageManager | `insertNewUerListWithModel:` | 实例方法 | 0x703f0 | 0x173630 | 未分析（仅登记） |
| 162 | BDNearbyMakeFriendsSubPageManager | `p_applyExcludedCallUIDSetToCurrentDisplay` | 实例方法 | 0x70588 | 0x173640 | 未分析（仅登记） |
| 163 | BDNearbyMakeFriendsSubPageManager | `p_constructWithModel:` | 实例方法 | 0x70320 | 0x173628 | 未分析（仅登记） |
| 164 | BDNearbyMakeFriendsSubPageManager | `p_parseWithModel:offset:isCached:sortType:` | 实例方法 | 0x700b8 | 0x173620 | 未分析（仅登记） |
| 165 | BDNearbyMakeFriendsSubPageManager | `updateExcludedCallUIDSet:` | 实例方法 | 0x70618 | 0x173648 | 未分析（仅登记） |
| 166 | BDNearbyMapSearchController | `p_fetchUserInfo` | 实例方法 | 0x72c40 | 0x1737a0 | 未分析（仅登记） |
| 167 | BDNearbyMapSearchController | `viewDidDisappear:` | 实例方法 | 0x72c10 | 0x173798 | 未分析（仅登记） |
| 168 | BDNearbyMapSearchController | `viewWillAppear:` | 实例方法 | 0x72bb8 | 0x173790 | 未分析（仅登记） |
| 169 | BDNearbyRecommendCell | `awakeFromNib` | 实例方法 | 0x6a740 | 0x173218 | 未分析（仅登记） |
| 170 | BDNearbyRecommendCell | `cellHeight` | 类方法 | 0x6a6e4 | 0x173210 | 未分析（仅登记） |
| 171 | BDNearbyRecommendCell | `initWithStyle:reuseIdentifier:` | 实例方法 | 0x6a7b0 | 0x173220 | 未分析（仅登记） |
| 172 | BDNearbySceneMatchingTableViewCell | `awakeFromNib` | 实例方法 | 0x6acf0 | 0x173270 | 未分析（仅登记） |
| 173 | BDNearbySceneMatchingTableViewCell | `cellHeight` | 类方法 | 0x6ac94 | 0x173268 | 未分析（仅登记） |
| 174 | BDNearbySceneMatchingTableViewCell | `initWithStyle:reuseIdentifier:` | 实例方法 | 0x6ad60 | 0x173278 | 未分析（仅登记） |
| 175 | BDNearbyScrollView | `gestureRecognizerShouldBegin:` | 实例方法 | 0x72164 | 0x173720 | 未分析（仅登记） |
| 176 | BDNearbyScrollView | `setContentOffset:` | 实例方法 | 0x722a0 | 0x173728 | 未分析（仅登记） |
| 177 | BDNearbyScrollView | `setContentOffset:animated:` | 实例方法 | 0x72384 | 0x173730 | 未分析（仅登记） |
| 178 | BDNearbyTopFixCallTableViewCell | `cellHeight` | 类方法 | 0x6abe0 | 0x173258 | 未分析（仅登记） |
| 179 | BDNearbyTopFixCallTableViewCell | `layoutSubviews` | 实例方法 | 0x6ac3c | 0x173260 | 未分析（仅登记） |
| 180 | BDNearbyTopFixView | `cancelSuspendMenu` | 实例方法 | 0x6a964 | 0x173240 | 未分析（仅登记） |
| 181 | BDNearbyTopFixView | `layoutSubviews` | 实例方法 | 0x6aaa4 | 0x173250 | 未分析（仅登记） |
| 182 | BDNearbyTopFixView | `p_shouldDisplayCallModule` | 实例方法 | 0x6a82c | 0x173228 | 未分析（仅登记） |
| 183 | BDNearbyTopFixView | `p_shouldShowCallModule` | 实例方法 | 0x6a888 | 0x173230 | 未分析（仅登记） |
| 184 | BDNearbyTopFixView | `suspendMenuInView:` | 实例方法 | 0x6a8e4 | 0x173238 | 未分析（仅登记） |
| 185 | BDNearbyTopFixView | `tabSwitchView:didSelectItemAt:previousSelectedIndex:` | 实例方法 | 0x6a9a4 | 0x173248 | 未分析（仅登记） |
| 186 | BDNearbyUpstairModel | `needUpstair` | 实例方法 | 0x75838 | 0x173868 | 未分析（仅登记） |
| 187 | BDNearybyMakeFriendsManager | `finalAdModel` | 实例方法 | 0x6e1a0 | 0x173478 | 未分析（仅登记） |
| 188 | BDNearybyMakeFriendsManager | `requestTopDataWithCompletionHandler:faildHandler:didGetAdModelHandler:failGetAdModelHandler:adxExposureSuccessHandler:adxExposureFailHandler:adxClickHandler:adxCloseHandler:` | 实例方法 | 0x6e260 | 0x173488 | 未分析（仅登记） |
| 189 | BDNearybyMakeFriendsManager | `secondPriceAdModel` | 实例方法 | 0x6e200 | 0x173480 | 未分析（仅登记） |
| 190 | BDNetworkAgent | `handleRequestResult:response:responseObject:error:` | 实例方法 | 0x7bae4 | 0x173bd0 | 未分析（仅登记） |
| 191 | BDNewNavigationBtn | `clickAction:` | 实例方法 | 0x71928 | 0x1736f8 | 未分析（仅登记） |
| 192 | BDNewNavigationBtn | `didMoveToWindow` | 实例方法 | 0x716e8 | 0x1736e8 | 未分析（仅登记） |
| 193 | BDNewNavigationBtn | `setHidden:` | 实例方法 | 0x7175c | 0x1736f0 | 未分析（仅登记） |
| 194 | BDNewNavigationBtn | `updateModel:` | 实例方法 | 0x71674 | 0x1736e0 | 未分析（仅登记） |
| 195 | BDNewNavigationTitleView | `p_updateViewAndConstraints` | 实例方法 | 0x72844 | 0x173760 | 未分析（仅登记） |
| 196 | BDNewNavigationTitleView | `updateWithModel:` | 实例方法 | 0x727c4 | 0x173758 | 未分析（仅登记） |
| 197 | BDNewNavigationView | `layoutSubviews` | 实例方法 | 0x71bac | 0x173708 | 未分析（仅登记） |
| 198 | BDNewNavigationView | `p_titleViewWidthWithModel:` | 实例方法 | 0x719ac | 0x173700 | 未分析（仅登记） |
| 199 | BDNewNavigationView | `selectNavAtIndex:` | 实例方法 | 0x71cb4 | 0x173718 | 未分析（仅登记） |
| 200 | BDNewNavigationView | `updateConfigModel:` | 实例方法 | 0x71c40 | 0x173710 | 未分析（仅登记） |
| 201 | BDNewPrivacySettingViewController | `changeChatScreenshotProtection:` | 实例方法 | 0x851b4 | 0x173e58 | 未分析（仅登记） |
| 202 | BDNewPrivacySettingViewController | `changeGlobalPeep:` | 实例方法 | 0x85048 | 0x173e50 | 未分析（仅登记） |
| 203 | BDNewPrivacySettingViewController | `updateStateWithSetting:` | 实例方法 | 0x84ef0 | 0x173e48 | 未分析（仅登记） |
| 204 | BDNewPrivacySettingViewController | `viewWillAppear:` | 实例方法 | 0x85320 | 0x173e60 | 未分析（仅登记） |
| 205 | BDPangleSplashAdManager | `showPangleSplash` | 实例方法 | 0x6f8d4 | 0x1735e0 | 未分析（仅登记） |
| 206 | BDPersonPrivacyAlbumCollectView | `privacy_photos_has_locked` | 实例方法 | 0x69ff4 | 0x1731d0 | 未分析（仅登记） |
| 207 | BDPersonPrivacyAlbumCollectView | `setPrivacy_photos_has_locked:` | 实例方法 | 0x69f84 | 0x1731c8 | 未分析（仅登记） |
| 208 | BDPersonPrivacyAlbumCollectView | `updatePrivateAlbumWithUid:photos:hasMore:islock:isAccessOpen:picNums:` | 实例方法 | 0x6a060 | 0x1731d8 | 未分析（仅登记） |
| 209 | BDPhotoBrowserBasicCell | `setAlbum_ban_save:` | 实例方法 | 0x6a62c | 0x173200 | 见 §3.5：HeIsUnblockAlbumSaveEnabled 开时强制参数为 0 再走 orig |
| 210 | BDPhotoBrowserBasicCell | `setFeed_pic_ban_save:` | 实例方法 | 0x6a688 | 0x173208 | 见 §3.5：同上 |
| 211 | BDPhotoBrowserController | `setIsChatProtection:` | 实例方法 | 0x6a5d0 | 0x1731f8 | 未分析（仅登记） |
| 212 | BDPhotoBrowserController | `setIsSecurity:` | 实例方法 | 0x6a574 | 0x1731f0 | 未分析（仅登记） |
| 213 | BDPhotoBrowserController | `setWaterMarkText:` | 实例方法 | 0x6a4ec | 0x1731e8 | 未分析（仅登记） |
| 214 | BDPhotoBrowserController | `waterMarkText` | 实例方法 | 0x6a488 | 0x1731e0 | 未分析（仅登记） |
| 215 | BDPhotoBrowserVideoCell | `layoutSubviews` | 实例方法 | 0x82944 | 0x173d68 | 未分析（仅登记） |
| 216 | BDPhotoBrowserVideoCell | `prefetchVideoData:` | 实例方法 | 0x82984 | 0x173d70 | 未分析（仅登记） |
| 217 | BDPhotoBrowserVideoCell | `setupVideoData:` | 实例方法 | 0x82a08 | 0x173d78 | 未分析（仅登记） |
| 218 | BDPhotoBrowserVideoCell | `startPlay` | 实例方法 | 0x82a8c | 0x173d80 | 未分析（仅登记） |
| 219 | BDPrivateChatSetingController | `heartSwitchClick:` | 实例方法 | 0x82324 | 0x173d00 | 未分析（仅登记） |
| 220 | BDPrivateChatSetingController | `viewDidAppear:` | 实例方法 | 0x8229c | 0x173cf8 | 未分析（仅登记） |
| 221 | BDPrivilegeService | `isHavingSomePrivilege` | 类方法 | 0x858f0 | 0x173ea8 | 见 §3.4：同上，返回 1 |
| 222 | BDPrivilegeService | `isHavingThePrivilege:` | 类方法 | 0x85878 | 0x173ea0 | 见 §3.4：HeIsLocalVIPEnabled 或 HeIsMapAvatarClearEnabled 开时返回 YES，否则走 orig |
| 223 | BDPrivilegeService | `needToBuyPrivilege:sender:` | 类方法 | 0x8594c | 0x173eb0 | 未分析（仅登记） |
| 224 | BDProfile | `expire_type` | 实例方法 | 0x855f8 | 0x173e80 | 未分析（仅登记） |
| 225 | BDProfile | `is_prohibit_chat_screenshot` | 实例方法 | 0x85670 | 0x173e88 | 未分析（仅登记） |
| 226 | BDProfile | `is_vip_annual` | 实例方法 | 0x85580 | 0x173e78 | 未分析（仅登记） |
| 227 | BDProfile | `vip_exp_lvl` | 实例方法 | 0x85508 | 0x173e70 | 未分析（仅登记） |
| 228 | BDProfile | `vip_grade` | 实例方法 | 0x85490 | 0x173e68 | 见 §3.4：返回 2 |
| 229 | BDRefreshAllScreenHeader | `isUpstair` | 实例方法 | 0x759b8 | 0x173880 | 未分析（仅登记） |
| 230 | BDRefreshAllScreenHeader | `layoutSubviews` | 实例方法 | 0x75894 | 0x173870 | 未分析（仅登记） |
| 231 | BDRefreshAllScreenHeader | `setImageWithURL:` | 实例方法 | 0x75908 | 0x173878 | 未分析（仅登记） |
| 232 | BDRefreshAllScreenHeader | `setUpstair:titleText:` | 实例方法 | 0x75a14 | 0x173888 | 未分析（仅登记） |
| 233 | BDRefreshAllScreenHeader | `setUpstair:titleText:pull_down_title:` | 实例方法 | 0x75a9c | 0x173890 | 未分析（仅登记） |
| 234 | BDRefreshAllScreenHeader | `showAdTip:text:` | 实例方法 | 0x75b50 | 0x173898 | 未分析（仅登记） |
| 235 | BDSVGAAnimationView | `playWithResource:bundle:completion:` | 实例方法 | 0x6b884 | 0x173320 | 见 §3.6：聊天内大表情动画时直接 return 不播放，否则走 orig |
| 236 | BDSVGAAnimationView | `playWithURLString:completion:` | 实例方法 | 0x6b960 | 0x173328 | 见 §3.6：同上 |
| 237 | BDSVGAAnimationView | `startAnimation` | 实例方法 | 0x6b80c | 0x173318 | 见 §3.6：聊天内大表情动画时拦截并 stopAnimation，否则走 orig |
| 238 | BDSecurityView | `secure_updateSecure:` | 实例方法 | 0x6d83c | 0x173418 | 未分析（仅登记） |
| 239 | BDSessionCallLiveHeader | `initWithFrame:` | 实例方法 | 0x6b3b0 | 0x1732e0 | 未分析（仅登记） |
| 240 | BDSessionCallLiveHeader | `layoutSubviews` | 实例方法 | 0x6b474 | 0x1732e8 | 未分析（仅登记） |
| 241 | BDSessionCallLiveHeader | `p_baseHeaderHeight` | 实例方法 | 0x6b4e4 | 0x1732f0 | 未分析（仅登记） |
| 242 | BDSessionCallLiveHeader | `p_contentHeight` | 实例方法 | 0x6b540 | 0x1732f8 | 未分析（仅登记） |
| 243 | BDSessionCallLiveHeader | `preferredHeight` | 类方法 | 0x6b27c | 0x1732d0 | 未分析（仅登记） |
| 244 | BDSessionCallLiveHeader | `preferredHeightForCallSection:liveSection:items:` | 类方法 | 0x6b2d8 | 0x1732d8 | 未分析（仅登记） |
| 245 | BDSessionCell | `configureSubviewsWithData:inSearchResultController:` | 实例方法 | 0x83108 | 0x173dc0 | 未分析（仅登记） |
| 246 | BDSessionCell | `layoutSubviews` | 实例方法 | 0x83198 | 0x173dc8 | 未分析（仅登记） |
| 247 | BDSessionCell | `prepareForReuse` | 实例方法 | 0x831d8 | 0x173dd0 | 未分析（仅登记） |
| 248 | BDSessionListHeader1 | `initWithFrame:` | 实例方法 | 0x6af24 | 0x173298 | 未分析（仅登记） |
| 249 | BDSessionListHeader1 | `layoutSubviews` | 实例方法 | 0x6afe8 | 0x1732a0 | 未分析（仅登记） |
| 250 | BDSessionListHeader1 | `p_baseHeaderHeight` | 实例方法 | 0x6b058 | 0x1732a8 | 未分析（仅登记） |
| 251 | BDSessionListHeader1 | `p_callListHeaderHeightWithTip:` | 实例方法 | 0x6b0b4 | 0x1732b0 | 未分析（仅登记） |
| 252 | BDSessionListHeader1 | `p_callNewGuestHeaderHeightWithTip:` | 实例方法 | 0x6b124 | 0x1732b8 | 未分析（仅登记） |
| 253 | BDSessionListHeader1 | `p_updateHeaderHeight` | 实例方法 | 0x6b194 | 0x1732c0 | 未分析（仅登记） |
| 254 | BDSessionPageController | `didClickNavigationItem:atIndex:` | 实例方法 | 0x71534 | 0x1736d8 | 未分析（仅登记） |
| 255 | BDSessionPageController | `viewDidAppear:` | 实例方法 | 0x710b8 | 0x1736c8 | 未分析（仅登记） |
| 256 | BDSessionPageController | `viewDidLayoutSubviews` | 实例方法 | 0x714f4 | 0x1736d0 | 未分析（仅登记） |
| 257 | BDSessionPageController | `viewWillAppear:` | 实例方法 | 0x71078 | 0x1736c0 | 未分析（仅登记） |
| 258 | BDSessionViewController | `p_sessionCallLiveHeaderIfNeeded` | 实例方法 | 0x6b21c | 0x1732c8 | 未分析（仅登记） |
| 259 | BDSettingViewController | `themeChanging:` | 实例方法 | 0x7f44c | 0x173bf8 | 未分析（仅登记） |
| 260 | BDSettingViewController | `viewDidLoad` | 实例方法 | 0x7f50c | 0x173c08 | 未分析（仅登记） |
| 261 | BDSettingViewController | `viewWillAppear:` | 实例方法 | 0x7f4cc | 0x173c00 | 未分析（仅登记） |
| 262 | BDSuperCallBannerView4 | `showNsnofyView` | 实例方法 | 0x7810c | 0x173920 | 未分析（仅登记） |
| 263 | BDTabSwitchView | `collectionView:didSelectItemAtIndexPath:` | 实例方法 | 0x70ed4 | 0x1736b0 | 未分析（仅登记） |
| 264 | BDTabSwitchView | `layoutSubviews` | 实例方法 | 0x70e14 | 0x1736a8 | 未分析（仅登记） |
| 265 | BDTabSwitchView | `moveSelectedIndicatorTo:animation:` | 实例方法 | 0x70d90 | 0x1736a0 | 未分析（仅登记） |
| 266 | BDTabSwitchView | `pointInside:withEvent:` | 实例方法 | 0x70c24 | 0x173698 | 未分析（仅登记） |
| 267 | BDTabSwitchView | `scrollToTabAtIndex:` | 实例方法 | 0x70fe8 | 0x1736b8 | 未分析（仅登记） |
| 268 | BDUserForSearchOrVisitorCell | `setShowBlur:` | 实例方法 | 0x73800 | 0x1737f0 | 未分析（仅登记） |
| 269 | BDUserForSearchOrVisitorCell | `showBlur` | 实例方法 | 0x737a4 | 0x1737e8 | 未分析（仅登记） |
| 270 | BDUserVisitorCell | `removeVistorAction:` | 实例方法 | 0x86234 | 0x173f18 | 未分析（仅登记） |
| 271 | BDUserVisitorCell | `setShowBlur:` | 实例方法 | 0x861cc | 0x173f10 | 未分析（仅登记） |
| 272 | BDUserVisitorCell | `showBlur` | 实例方法 | 0x86168 | 0x173f08 | 未分析（仅登记） |
| 273 | BDVIPPrivilegeConfigModel | `is_global_view_secretly` | 实例方法 | 0x86108 | 0x173f00 | 未分析（仅登记） |
| 274 | BDVideoFileManager | `deleteAllVideos` | 实例方法 | 0x825f0 | 0x173d38 | 未分析（仅登记） |
| 275 | BDVideoFileManager | `deleteVideoPath:` | 实例方法 | 0x82650 | 0x173d40 | 未分析（仅登记） |
| 276 | BDVisitBottomView | `initWithFrame:` | 实例方法 | 0x86b7c | 0x173f88 | 未分析（仅登记） |
| 277 | BMapDeviceInfo | `isJailBreak` | 类方法 | 0x7ba2c | 0x173bc0 | 未分析（仅登记） |
| 278 | BUDeviceHelper | `bu_isJailBroken` | 类方法 | 0x7b974 | 0x173bb0 | 未分析（仅登记） |
| 279 | BUNativeAdsManager | `loadAdData` | 实例方法 | 0x6ef6c | 0x173530 | 未分析（仅登记） |
| 280 | BUNativeAdsManager | `loadAdDataWithCount:` | 实例方法 | 0x6efd8 | 0x173538 | 未分析（仅登记） |
| 281 | BUNativeExpressAdManager | `loadAdData` | 实例方法 | 0x6f058 | 0x173540 | 未分析（仅登记） |
| 282 | BUNativeExpressAdManager | `loadAdDataWithCount:` | 实例方法 | 0x6f0c4 | 0x173548 | 未分析（仅登记） |
| 283 | BaiduMobAdDeviceInfo | `isJailBroken` | 类方法 | 0x7b8bc | 0x173ba0 | 未分析（仅登记） |
| 284 | BaseExtra | `adms_operating` | 实例方法 | 0x78008 | 0x173910 | 未分析（仅登记） |
| 285 | BluedFileCache | `clearAllCache` | 类方法 | 0x82590 | 0x173d30 | 未分析（仅登记） |
| 286 | BluedFileCache | `deleteFlashListFromFile` | 类方法 | 0x82530 | 0x173d28 | 见 §3.5：闪照/闪视频转正常开时直接 return，不删文件、不走 orig |
| 287 | BluedTabBar | `hitTest:withEvent:` | 实例方法 | 0x848d8 | 0x173e08 | 未分析（仅登记） |
| 288 | BluedTabBar | `layoutSubviews` | 实例方法 | 0x8451c | 0x173e00 | 未分析（仅登记） |
| 289 | CALayer | `hideFromCapture:` | 实例方法 | 0x6d918 | 0x173420 | 未分析（仅登记） |
| 290 | CLLocation | `altitude` | 实例方法 | 0x86e6c | 0x173fa0 | 见 §3.3：海拔欺骗（细节见 §5 未闭合） |
| 291 | CLLocation | `coordinate` | 实例方法 | 0x86d70 | 0x173f98 | 见 §3.3：虚拟定位开且经纬度非 0 时返回 UserDefaults 的 latitude/longitude，否则走 orig |
| 292 | CLLocationManager | `location` | 实例方法 | 0x872ec | 0x173fb8 | 未分析（仅登记） |
| 293 | CLLocationManager | `requestLocation` | 实例方法 | 0x8710c | 0x173fb0 | 未分析（仅登记） |
| 294 | CLLocationManager | `startUpdatingLocation` | 实例方法 | 0x86ec8 | 0x173fa8 | 见 §3.3：虚拟定位开时直接给 delegate 喂假坐标，不启动真 GPS |
| 295 | CLLocationManager | `stopUpdatingLocation` | 实例方法 | 0x87354 | 0x173fc0 | 未分析（仅登记） |
| 296 | CSJNativeAdsManager | `loadAdDataWithCount:` | 实例方法 | 0x6ea70 | 0x1734e0 | 未分析（仅登记） |
| 297 | CSJNativeAdsManager | `loadAdDataWithCount:invokeByPublisher:` | 实例方法 | 0x6eaf0 | 0x1734e8 | 未分析（仅登记） |
| 298 | CSJNativeExpressAdManager | `loadAdData` | 实例方法 | 0x6eb78 | 0x1734f0 | 未分析（仅登记） |
| 299 | CSJNativeExpressAdManager | `loadAdDataWithCount:` | 实例方法 | 0x6ebe4 | 0x1734f8 | 未分析（仅登记） |
| 300 | CSJNativeExpressAdManager | `loadAdDataWithCount:invokeByPublisher:` | 实例方法 | 0x6ec64 | 0x173500 | 未分析（仅登记） |
| 301 | CSJSplashAd | `loadAdData` | 实例方法 | 0x6f144 | 0x173550 | 未分析细节（仅登记；27 条指令尾调用路径） |
| 302 | CSJSplashAd | `showSplashViewInRootViewController:` | 实例方法 | 0x6f1b0 | 0x173558 | 未分析（仅登记） |
| 303 | DLDebuggerChecker | `AmIbeingDebugged` | 类方法 | 0x7b268 | 0x173b20 | 未分析（仅登记） |
| 304 | DLDebuggerChecker | `denyDebugger` | 类方法 | 0x7b2c4 | 0x173b28 | 未分析（仅登记） |
| 305 | DLDebuggerChecker | `hasWatchPoint` | 类方法 | 0x7b31c | 0x173b30 | 未分析（仅登记） |
| 306 | DLJailbreakChecker | `amIJailBroken` | 类方法 | 0x7a694 | 0x173a20 | 未分析（仅登记） |
| 307 | DLJailbreakChecker | `amIRunInEmulator` | 类方法 | 0x7a6f0 | 0x173a28 | 未分析（仅登记） |
| 308 | DLJailbreakChecker | `canOpenURLFromList:` | 类方法 | 0x7a74c | 0x173a30 | 未分析（仅登记） |
| 309 | DLJailbreakChecker | `checkDYLD` | 类方法 | 0x7a7d0 | 0x173a38 | 未分析（仅登记） |
| 310 | DLJailbreakChecker | `checkExistenceOfSuspiciousFiles` | 类方法 | 0x7a82c | 0x173a40 | 未分析（仅登记） |
| 311 | DLJailbreakChecker | `checkFork` | 类方法 | 0x7a888 | 0x173a48 | 未分析（仅登记） |
| 312 | DLJailbreakChecker | `checkRestrictedDirectoriesWriteable` | 类方法 | 0x7a8e4 | 0x173a50 | 未分析（仅登记） |
| 313 | DLJailbreakChecker | `checkSuspiciousFilesCanBeOpened` | 类方法 | 0x7a940 | 0x173a58 | 未分析（仅登记） |
| 314 | DLJailbreakChecker | `checkSymbolicLinks` | 类方法 | 0x7a99c | 0x173a60 | 未分析（仅登记） |
| 315 | DLJailbreakChecker | `checkURLSchemes` | 类方法 | 0x7a9f8 | 0x173a68 | 未分析（仅登记） |
| 316 | DLJailbreakChecker | `emulatorCheckCompile` | 类方法 | 0x7aa54 | 0x173a70 | 未分析（仅登记） |
| 317 | DLJailbreakChecker | `emulatorCheckRuntime` | 类方法 | 0x7aab0 | 0x173a78 | 未分析（仅登记） |
| 318 | DLJailbreakChecker | `performChecks` | 类方法 | 0x7ab0c | 0x173a80 | 未分析（仅登记） |
| 319 | DLReverseEngineeringToolsChecker | `amIreverseEngineered` | 类方法 | 0x7b018 | 0x173af0 | 未分析（仅登记） |
| 320 | DLReverseEngineeringToolsChecker | `checkPSelectFlag` | 类方法 | 0x7b074 | 0x173af8 | 未分析（仅登记） |
| 321 | DLReverseEngineeringToolsChecker | `p_canOpenLocalConnection:` | 类方法 | 0x7b0d0 | 0x173b00 | 未分析（仅登记） |
| 322 | DLReverseEngineeringToolsChecker | `p_chechDYLD` | 类方法 | 0x7b154 | 0x173b08 | 未分析（仅登记） |
| 323 | DLReverseEngineeringToolsChecker | `p_checkExistenceOfSuspiciousFiles` | 类方法 | 0x7b1b0 | 0x173b10 | 未分析（仅登记） |
| 324 | DLReverseEngineeringToolsChecker | `p_checkOpenedPorts` | 类方法 | 0x7b20c | 0x173b18 | 未分析（仅登记） |
| 325 | DLRiskAppChecker | `getAutoToolsApp` | 类方法 | 0x7b378 | 0x173b38 | 未分析（仅登记） |
| 326 | DLRiskAppChecker | `getCrackingToolApp` | 类方法 | 0x7b404 | 0x173b40 | 未分析（仅登记） |
| 327 | DLRiskAppChecker | `getRiskApps` | 类方法 | 0x7b490 | 0x173b48 | 未分析（仅登记） |
| 328 | DLRiskInfo | `isAppEncrypted` | 类方法 | 0x7ab68 | 0x173a88 | 未分析（仅登记） |
| 329 | DLRiskInfo | `isAppStoreInstalled` | 类方法 | 0x7abc4 | 0x173a90 | 未分析（仅登记） |
| 330 | DLRiskInfo | `isCydiaSubstrateInstalled` | 类方法 | 0x7ac20 | 0x173a98 | 未分析（仅登记） |
| 331 | DLRiskInfo | `isFalsifyMachO` | 类方法 | 0x7ac7c | 0x173aa0 | 未分析（仅登记） |
| 332 | DLRiskInfo | `isFishhooked` | 类方法 | 0x7acd8 | 0x173aa8 | 未分析（仅登记） |
| 333 | DLRiskInfo | `isFishhooked2` | 类方法 | 0x7ad34 | 0x173ab0 | 未分析（仅登记） |
| 334 | DLRiskInfo | `isHooked` | 类方法 | 0x7ad90 | 0x173ab8 | 未分析（仅登记） |
| 335 | DLRiskInfo | `isInjectedDylib` | 类方法 | 0x7adec | 0x173ac0 | 未分析（仅登记） |
| 336 | DLRiskInfo | `isStartUsedSecureKernel` | 类方法 | 0x7ae4c | 0x173ac8 | 未分析（仅登记） |
| 337 | DLRiskInfo | `systemIsJailbreak` | 类方法 | 0x7aea8 | 0x173ad0 | 未分析（仅登记） |
| 338 | DLRiskInfo | `systemIsSimulator` | 类方法 | 0x7af04 | 0x173ad8 | 未分析（仅登记） |
| 339 | DLSystemInfo | `systemIsJailbreak` | 类方法 | 0x7af60 | 0x173ae0 | 未分析（仅登记） |
| 340 | DLSystemInfo | `systemIsSimulator` | 类方法 | 0x7afbc | 0x173ae8 | 未分析（仅登记） |
| 341 | EBAppLogDeviceHelper | `isJailBroken` | 类方法 | 0x7b918 | 0x173ba8 | 未分析（仅登记） |
| 342 | GCStorageManager | `clearExpireData` | 实例方法 | 0x82738 | 0x173d48 | 未分析（仅登记） |
| 343 | GJIMChatSessionModel | `soulmate_enable` | 实例方法 | 0x81a2c | 0x173c98 | 未分析（仅登记） |
| 344 | GJIMChatSessionModel | `soulmate_stage1` | 实例方法 | 0x81a88 | 0x173ca0 | 未分析（仅登记） |
| 345 | GJIMChatSessionModel | `soulmate_stage2` | 实例方法 | 0x81ae4 | 0x173ca8 | 未分析（仅登记） |
| 346 | GJIMDBService | `gji_deleteAllTempMessagesForSessionWithToken:` | 类方法 | 0x828bc | 0x173d60 | 未分析（仅登记） |
| 347 | GJIMDBService | `gji_insertForMessages:` | 类方法 | 0x8279c | 0x173d50 | 未分析（仅登记） |
| 348 | GJIMDBService | `gji_insertForMessages:complete:` | 类方法 | 0x82818 | 0x173d58 | 未分析（仅登记） |
| 349 | GJIMMessageModel | `initWithPushPackage:` | 实例方法 | 0x823b8 | 0x173d08 | 见 §3.1：配合 p_handlePushPackage: 的消息改写 |
| 350 | GJIMMessageModel | `is_prohibit_chat_screenshot` | 实例方法 | 0x82400 | 0x173d10 | 未分析（仅登记） |
| 351 | GJIMSessionService | `p_handlePushPackage:` | 实例方法 | 0x812ac | 0x173c88 | 见 §3.1：type=55 撤回改写后仍走 orig（不丢弃） |
| 352 | GJIMSessionService | `setSoulmate_enable:soulmate_stage1:soulmate_stage2:soulmate_type:byToken:` | 实例方法 | 0x8197c | 0x173c90 | 未分析（仅登记） |
| 353 | GMNativeAdsManager | `loadAdDataWithCount:` | 实例方法 | 0x6edd8 | 0x173518 | 未分析（仅登记） |
| 354 | GMNativeAdsManager | `loadAdDataWithMediaSlotConfigIDs:sign:` | 实例方法 | 0x6ee58 | 0x173520 | 未分析（仅登记） |
| 355 | GMNativeExpressAdManager | `loadAdDataWithCount:` | 实例方法 | 0x6eeec | 0x173528 | 未分析（仅登记） |
| 356 | GMSplashAd | `loadAdData` | 实例方法 | 0x6f23c | 0x173560 | 未分析（仅登记） |
| 357 | GMSplashAd | `loadAdDataWithMediaSlotConfigIDs:sign:` | 实例方法 | 0x6f2a8 | 0x173568 | 未分析（仅登记） |
| 358 | GMSplashAd | `showSplashViewInRootViewController:` | 实例方法 | 0x6f33c | 0x173570 | 未分析（仅登记） |
| 359 | GTCDeviceUtils | `isJailbreak` | 类方法 | 0x7ba88 | 0x173bc8 | 未分析（仅登记） |
| 360 | GtkDbStore | `cleanExpireData` | 实例方法 | 0x8245c | 0x173d18 | 未分析（仅登记） |
| 361 | GtkDbStore | `cleanExpireDataInPaylodMsg:` | 实例方法 | 0x824bc | 0x173d20 | 未分析（仅登记） |
| 362 | HPGrowingTextView | `becomeFirstResponder` | 实例方法 | 0x8aacc | 0x174078 | 未分析（仅登记） |
| 363 | HPTextViewInternal | `becomeFirstResponder` | 实例方法 | 0x8ab28 | 0x174080 | 未分析（仅登记） |
| 364 | HPTextViewInternal | `canBecomeFirstResponder` | 实例方法 | 0x8ab84 | 0x174088 | 未分析（仅登记） |
| 365 | HPTextViewInternal | `insertText:` | 实例方法 | 0x8ac20 | 0x174090 | 未分析（仅登记） |
| 366 | HPTextViewInternal | `setMarkedText:selectedRange:` | 实例方法 | 0x8aca4 | 0x174098 | 未分析（仅登记） |
| 367 | HomeDataProvider | `fromSourse` | 实例方法 | 0x856e8 | 0x173e90 | 未分析（仅登记） |
| 368 | IrisdtApmCommonUtil | `systemIsJailbreak` | 类方法 | 0x7b51c | 0x173b50 | 未分析（仅登记） |
| 369 | MessageLocationViewController | `p_startPOIListSearchWithKeywords:` | 实例方法 | 0x80dc0 | 0x173c28 | 未分析（仅登记） |
| 370 | MessageLocationViewController | `p_startRegeoPOISearchWithLatitude:longitude:` | 实例方法 | 0x8007c | 0x173c18 | 未分析（仅登记） |
| 371 | MessageLocationViewController | `tableView:didSelectRowAtIndexPath:` | 实例方法 | 0x80be4 | 0x173c20 | 未分析（仅登记） |
| 372 | MessageLocationViewController | `viewWillDisappear:` | 实例方法 | 0x80e94 | 0x173c30 | 未分析（仅登记） |
| 373 | NSBundle | `bundleIdentifier` | 实例方法 | 0x7fd64 | 0x173c10 | 未分析（仅登记） |
| 374 | NSMutableURLRequest | `initWithURL:` | 实例方法 | 0x72ff0 | 0x1737b8 | 未分析（仅登记） |
| 375 | NSMutableURLRequest | `initWithURL:cachePolicy:timeoutInterval:` | 实例方法 | 0x73164 | 0x1737c0 | 未分析（仅登记） |
| 376 | NSMutableURLRequest | `requestWithURL:` | 类方法 | 0x72cf0 | 0x1737a8 | 未分析（仅登记） |
| 377 | NSMutableURLRequest | `requestWithURL:cachePolicy:timeoutInterval:` | 类方法 | 0x72e60 | 0x1737b0 | 未分析（仅登记） |
| 378 | NSURL | `URLWithString:` | 类方法 | 0x6dcc0 | 0x173438 | 未分析（仅登记） |
| 379 | NearAdsManager | `adsModel` | 实例方法 | 0x6e93c | 0x1734c8 | 未分析（仅登记） |
| 380 | NewKeyBoard | `addButtonPressed:` | 实例方法 | 0x6bcdc | 0x173360 | 未分析（仅登记） |
| 381 | NewKeyBoard | `addPicPressed:` | 实例方法 | 0x6bd74 | 0x173368 | 未分析（仅登记） |
| 382 | NewKeyBoard | `giftButtonPressed:` | 实例方法 | 0x6be0c | 0x173370 | 未分析（仅登记） |
| 383 | NewKeyBoard | `layoutSubviews` | 实例方法 | 0x6bbfc | 0x173350 | 未分析（仅登记） |
| 384 | NewKeyBoard | `setBoardDown` | 实例方法 | 0x6bbb4 | 0x173348 | 未分析（仅登记） |
| 385 | NewKeyBoard | `sinaFaceBoardPressed:` | 实例方法 | 0x6bc44 | 0x173358 | 未分析（仅登记） |
| 386 | NewKeyBoardPhotoView | `layoutSubviews` | 实例方法 | 0x79138 | 0x1739a8 | 未分析（仅登记） |
| 387 | NewKeyBoardPhotoView | `p_showSettingBubbleWithItem:hostView:` | 实例方法 | 0x78d30 | 0x173990 | 未分析（仅登记） |
| 388 | NewKeyBoardPhotoView | `p_systemPhotoVertify:` | 实例方法 | 0x79008 | 0x1739a0 | 未分析（仅登记） |
| 389 | NewKeyBoardPhotoView | `p_vertifyItem` | 实例方法 | 0x78f24 | 0x173998 | 未分析（仅登记） |
| 390 | PrivateChatViewController | `changeNavRightView:` | 实例方法 | 0x6c290 | 0x1733b0 | 未分析（仅登记） |
| 391 | PrivateChatViewController | `p_ifShowMatchEmojiView` | 实例方法 | 0x6c3c8 | 0x1733c0 | 未分析（仅登记） |
| 392 | PrivateChatViewController | `p_startVideoChat` | 实例方法 | 0x6bea4 | 0x173378 | 未分析（仅登记） |
| 393 | PrivateChatViewController | `tableView:cellForRowAtIndexPath:` | 实例方法 | 0x6c300 | 0x1733b8 | 未分析（仅登记） |
| 394 | PrivateChatViewController | `videoChatEnded:` | 实例方法 | 0x6bff4 | 0x173388 | 未分析（仅登记） |
| 395 | PrivateChatViewController | `videoOrAudioConnect:` | 实例方法 | 0x6bf48 | 0x173380 | 未分析（仅登记） |
| 396 | PrivateChatViewController | `viewDidAppear:` | 实例方法 | 0x6c250 | 0x1733a8 | 未分析（仅登记） |
| 397 | PrivateChatViewController | `viewDidLayoutSubviews` | 实例方法 | 0x6c13c | 0x173398 | 未分析（仅登记） |
| 398 | PrivateChatViewController | `viewWillAppear:` | 实例方法 | 0x6c1b0 | 0x1733a0 | 未分析（仅登记） |
| 399 | PrivateChatViewController | `viewWillDisappear:` | 实例方法 | 0x6c090 | 0x173390 | 未分析（仅登记） |
| 400 | RecentlyVisitorViewController | `loadMoreVisitor` | 实例方法 | 0x867b0 | 0x173f60 | 未分析（仅登记） |
| 401 | RecentlyVisitorViewController | `p_needToBuyVip` | 实例方法 | 0x8670c | 0x173f50 | 未分析（仅登记） |
| 402 | RecentlyVisitorViewController | `p_processWithNewVisitors:` | 实例方法 | 0x867f0 | 0x173f68 | 未分析（仅登记） |
| 403 | RecentlyVisitorViewController | `refreshVisitor` | 实例方法 | 0x86768 | 0x173f58 | 未分析（仅登记） |
| 404 | RecentlyVisitorViewController | `tableView:numberOfRowsInSection:` | 实例方法 | 0x86870 | 0x173f70 | 未分析（仅登记） |
| 405 | RecentlyVisitorViewController | `tableView:willDisplayCell:forRowAtIndexPath:` | 实例方法 | 0x86994 | 0x173f80 | 未分析（仅登记） |
| 406 | RecentlyVisitorViewController | `viewDidAppear:` | 实例方法 | 0x86954 | 0x173f78 | 未分析（仅登记） |
| 407 | SDWebImageManager | `loadImageWithURL:options:context:progress:completed:` | 实例方法 | 0x732f8 | 0x1737c8 | 未分析（仅登记） |
| 408 | SDWebImageManager | `loadImageWithURL:options:progress:completed:` | 实例方法 | 0x73500 | 0x1737d0 | 未分析（仅登记） |
| 409 | TXUGCLicenseChecker | `isEnterpriseFunctionSupport` | 类方法 | 0x81014 | 0x173c50 | 未分析（仅登记） |
| 410 | TXUGCLicenseChecker | `isEnterpriseProFunctionSupport` | 类方法 | 0x81070 | 0x173c58 | 未分析（仅登记） |
| 411 | TXUGCLicenseChecker | `isFunctionSupport:` | 类方法 | 0x80eec | 0x173c38 | 未分析（仅登记） |
| 412 | TXUGCLicenseChecker | `isIMPluginFunctionSupport` | 类方法 | 0x810cc | 0x173c60 | 未分析（仅登记） |
| 413 | TXUGCLicenseChecker | `isSimpleFunctionSupport` | 类方法 | 0x80f5c | 0x173c40 | 未分析（仅登记） |
| 414 | TXUGCLicenseChecker | `isStandardFunctionSupport` | 类方法 | 0x80fb8 | 0x173c48 | 未分析（仅登记） |
| 415 | TXVodLicenseCheckManager | `checkValid:` | 实例方法 | 0x81128 | 0x173c68 | 未分析（仅登记） |
| 416 | TXVodLicenseCheckManager | `checkValidForPlayerMonet` | 实例方法 | 0x81198 | 0x173c70 | 未分析（仅登记） |
| 417 | TXVodLicenseCheckManager | `checkValidForPlayerStandard` | 实例方法 | 0x811f4 | 0x173c78 | 未分析（仅登记） |
| 418 | TXVodLicenseCheckManager | `isCheckCountLEThreshold` | 实例方法 | 0x81250 | 0x173c80 | 未分析（仅登记） |
| 419 | UIApplication | `openURL:` | 实例方法 | 0x73934 | 0x173800 | 未分析（仅登记） |
| 420 | UIApplication | `openURL:options:completionHandler:` | 实例方法 | 0x7385c | 0x1737f8 | 未分析（仅登记） |
| 421 | UIDevice | `bd_isJailBreak` | 类方法 | 0x7b580 | 0x173b58 | 未分析（仅登记） |
| 422 | UIDevice | `bd_isJailBreakNew` | 类方法 | 0x7b5dc | 0x173b60 | 未分析（仅登记） |
| 423 | UIDevice | `p_isJailBrokenFive` | 类方法 | 0x7b7a8 | 0x173b88 | 未分析（仅登记） |
| 424 | UIDevice | `p_isJailBrokenFour` | 类方法 | 0x7b74c | 0x173b80 | 未分析（仅登记） |
| 425 | UIDevice | `p_isJailBrokenOne` | 类方法 | 0x7b638 | 0x173b68 | 未分析（仅登记） |
| 426 | UIDevice | `p_isJailBrokenSeven` | 类方法 | 0x7b860 | 0x173b98 | 未分析（仅登记） |
| 427 | UIDevice | `p_isJailBrokenSix` | 类方法 | 0x7b804 | 0x173b90 | 未分析（仅登记） |
| 428 | UIDevice | `p_isJailBrokenThree` | 类方法 | 0x7b6f0 | 0x173b78 | 未分析（仅登记） |
| 429 | UIDevice | `p_isJailBrokenTwo` | 类方法 | 0x7b694 | 0x173b70 | 未分析（仅登记） |
| 430 | UIScrollView | `setFrame:` | 实例方法 | 0x86c24 | 0x173f90 | 未分析（仅登记） |
| 431 | UITableView | `cellForRowAtIndexPath:` | 实例方法 | 0x70988 | 0x173678 | 未分析（仅登记） |
| 432 | UITableView | `dequeueReusableCellWithIdentifier:forIndexPath:` | 实例方法 | 0x70a68 | 0x173688 | 未分析（仅登记） |
| 433 | UITableView | `heightForRowAtIndexPath:` | 实例方法 | 0x70a5c | 0x173680 | 未分析（仅登记） |
| 434 | UIViewController | `viewDidLoad` | 实例方法 | 0x87408 | 0x173fc8 | 未分析（仅登记） |
| 435 | UserBasic | `distance` | 实例方法 | 0x81d98 | 0x173cd0 | 未分析（仅登记） |
| 436 | UserBasic | `is_hide_distance` | 实例方法 | 0x81f14 | 0x173cd8 | 未分析（仅登记） |
| 437 | UserBasic | `is_hide_last_operate` | 实例方法 | 0x82180 | 0x173ce8 | 未分析（仅登记） |
| 438 | UserBasic | `last_operate` | 实例方法 | 0x82080 | 0x173ce0 | 未分析（仅登记） |
| 439 | UserBasic | `location` | 实例方法 | 0x81c54 | 0x173cc8 | 未分析（仅登记） |
| 440 | UserBasic | `soulmate_enable` | 实例方法 | 0x81b40 | 0x173cb0 | 未分析（仅登记） |
| 441 | UserBasic | `soulmate_stage1` | 实例方法 | 0x81b9c | 0x173cb8 | 未分析（仅登记） |
| 442 | UserBasic | `soulmate_stage2` | 实例方法 | 0x81bf8 | 0x173cc0 | 未分析（仅登记） |
| 443 | UserInformation | `distance` | 实例方法 | 0x85c90 | 0x173ee0 | 未分析（仅登记） |
| 444 | UserInformation | `ip_location` | 实例方法 | 0x85fd0 | 0x173ef8 | 未分析（仅登记） |
| 445 | UserInformation | `is_global_view_secretly` | 实例方法 | 0x85af0 | 0x173ed0 | 未分析（仅登记） |
| 446 | UserInformation | `is_hide_last_operate` | 实例方法 | 0x85f0c | 0x173ef0 | 未分析（仅登记） |
| 447 | UserInformation | `last_operate` | 实例方法 | 0x85e0c | 0x173ee8 | 未分析（仅登记） |
| 448 | UserInformation | `location` | 实例方法 | 0x85b4c | 0x173ed8 | 未分析（仅登记） |
| 449 | UserSetting | `is_global_view_secretly` | 实例方法 | 0x859d4 | 0x173eb8 | 未分析（仅登记） |
| 450 | UserSetting | `is_prohibit_chat_screenshot` | 实例方法 | 0x85a34 | 0x173ec0 | 未分析（仅登记） |
| 451 | WXApi | `isWXAppInstalled` | 类方法 | 0x830f0 | 0x173da8 | 未分析（仅登记） |
| 452 | WXApi | `isWXAppSupportApi` | 类方法 | 0x830f8 | 0x173db0 | 未分析（仅登记） |
| 453 | WXApi | `isWXAppSupportStateAPI` | 类方法 | 0x83100 | 0x173db8 | 未分析（仅登记） |
| 454 | ZXSDKUtils | `isJailbreak` | 类方法 | 0x7b9d0 | 0x173bb8 | 未分析（仅登记） |
| 455 | _TtC5Blued16BDCustomMenuView | `collectionView:cellForItemAtIndexPath:` | 实例方法 | 0x8b1ec | 0x1740b0 | 未分析（仅登记） |
| 456 | _TtC5Blued16BDCustomMenuView | `collectionView:didSelectItemAtIndexPath:` | 实例方法 | 0x8b434 | 0x1740b8 | 未分析（仅登记） |
| 457 | _TtC5Blued16BDCustomMenuView | `setMenuItems:` | 实例方法 | 0x8ae54 | 0x1740a8 | 未分析（仅登记） |
| 458 | _TtC5Blued16BDCustomMenuView | `showMenuFrom:in:tableView:isText:` | 实例方法 | 0x8ad40 | 0x1740a0 | 未分析（仅登记） |
| 459 | _TtC5Blued16BDSCallImageCell | `layoutSubviews` | 实例方法 | 0x739b0 | 0x173808 | 未分析（仅登记） |
| 460 | _TtC5Blued16BDSCallImageCell | `prepareForReuse` | 实例方法 | 0x73ab0 | 0x173810 | 未分析（仅登记） |
| 461 | _TtC5Blued19BDPersonInfoTagView | `setUserInfo:` | 实例方法 | 0x89ff8 | 0x174060 | 未分析（仅登记） |
| 462 | _TtC5Blued22BDBaseADXTableViewCell | `didEndDisplayingCell` | 实例方法 | 0x70930 | 0x173670 | 未分析（仅登记） |
| 463 | _TtC5Blued22BDBaseADXTableViewCell | `willDisplayCell` | 实例方法 | 0x708d8 | 0x173668 | 未分析（仅登记） |
| 464 | _TtC5Blued22BDSuperCallBannerView3 | `showNsnofyView` | 实例方法 | 0x780b4 | 0x173918 | 未分析（仅登记） |
| 465 | _TtC5Blued29BDSCallPhotoBrowserController | `collectionView:cellForItemAtIndexPath:` | 实例方法 | 0x73fb8 | 0x173830 | 未分析（仅登记） |
| 466 | _TtC5Blued29BDSCallPhotoBrowserController | `viewDidAppear:` | 实例方法 | 0x73cf8 | 0x173828 | 未分析（仅登记） |
| 467 | _TtC5Blued29BDSCallPhotoBrowserController | `viewDidLayoutSubviews` | 实例方法 | 0x73c80 | 0x173820 | 未分析（仅登记） |
| 468 | _TtC5Blued29BDSCallPhotoBrowserController | `viewWillAppear:` | 实例方法 | 0x73c40 | 0x173818 | 未分析（仅登记） |
| 469 | _TtC5Blued38BDADX_KS_Splash_Client_Bidding_Manager | `show_KS_Splash` | 实例方法 | 0x6f764 | 0x1735c0 | 未分析（仅登记） |
| 470 | _TtC5Blued39BDADXNearbyMakeFriendsGridTableViewCell | `getDefaultHeight` | 类方法 | 0x6e428 | 0x173490 | 未分析（仅登记） |
| 471 | _TtC5Blued39BDADXNearbyMakeFriendsGridTableViewCell | `startProcessingAdsWithOriginalAdInfoForAdx:` | 实例方法 | 0x6e484 | 0x173498 | 未分析（仅登记） |
| 472 | _TtC5Blued39BDADX_GDT_Splash_Client_Bidding_Manager | `show_GDT_Splash` | 实例方法 | 0x6f7c0 | 0x1735c8 | 未分析（仅登记） |
| 473 | _TtC5Blued39BDADX_GDT_Splash_Server_Bidding_Manager | `show_GDT_Splash` | 实例方法 | 0x6f81c | 0x1735d0 | 未分析（仅登记） |
| 474 | _TtC5Blued41BDADXNearbyMakeFriendsGridSelfExpressView | `didMoveToSuperview` | 实例方法 | 0x6dea8 | 0x173440 | 未分析（仅登记） |
| 475 | _TtC5Blued41BDADXNearbyMakeFriendsSelfExpressListView | `didMoveToSuperview` | 实例方法 | 0x6df80 | 0x173450 | 未分析（仅登记） |
| 476 | _TtC5Blued41BDADX_Baidu_Splash_Client_Bidding_Manager | `show_Baidu_Splash` | 实例方法 | 0x6f878 | 0x1735d8 | 未分析（仅登记） |
| 477 | _TtC5Blued42BDADX_Pangle_Splash_Client_Bidding_Manager | `show_Pangle_Splash` | 实例方法 | 0x6f6ac | 0x1735b0 | 未分析（仅登记） |
| 478 | _TtC5Blued43BDADX_GroMore_Splash_Client_Bidding_Manager | `show_GroMore_Splash` | 实例方法 | 0x6f708 | 0x1735b8 | 未分析（仅登记） |
| 479 | _TtC5Blued47BDADX_Blued_Splash_Image_Client_Bidding_Manager | `show_Blued_Splash_Image` | 实例方法 | 0x6f5f4 | 0x1735a0 | 未分析（仅登记） |
| 480 | _TtC5Blued47BDADX_Blued_Splash_Video_Client_Bidding_Manager | `show_Blued_Splash_Video` | 实例方法 | 0x6f650 | 0x1735a8 | 未分析（仅登记） |
| 481 | _TtC5Blued50BDADXNearbyMakeFriendsGridSelfExpressViewAddToCell | `didMoveToSuperview` | 实例方法 | 0x6df14 | 0x173448 | 未分析（仅登记） |
| 482 | _TtC5Blued50BDADXNearbyMakeFriendsSelfExpressListTableViewCell | `didMoveToSuperview` | 实例方法 | 0x6dfec | 0x173458 | 未分析（仅登记） |
| 483 | _TtC5Blued50BDADXNearbyMakeFriendsSelfExpressListTableViewCell | `getDefaultHeight` | 类方法 | 0x6e058 | 0x173460 | 未分析（仅登记） |
| 484 | _TtC5Blued50BDADXNearbyMakeFriendsSelfExpressListTableViewCell | `startProcessingAdsWithOriginalAdInfoForAdx:` | 实例方法 | 0x6e0b4 | 0x173468 | 未分析（仅登记） |
| 485 | _TtC5Blued54BDADXNearbyMakeFriendsGridTemplateExpressViewAddToCell | `didMoveToSuperview` | 实例方法 | 0x6e134 | 0x173470 | 未分析（仅登记） |

### 2.2 `_class_addMethod`（13 条，新方法注入，无 orig）

| # | 类 | 新方法 | replacement | types | 备注 |
|---|---|---|---|---|---|
| 1 | BDNearbyListTableViewCell | `heis_albumStripCreatingIfNeeded:` | 0x747e0 | UNKNOWN | 身边列表 cell 相册条创建；types UNKNOWN（栈构造字符串未解码） |
| 2 | BDNearbyListTableViewCell | `heis_refreshAlbumStrip` | 0x748dc | UNKNOWN | 身边列表 cell 相册条刷新；types UNKNOWN |
| 3 | BDNearbyListCardCell | `heis_cardStripCreatingIfNeeded:` | 0x75334 | UNKNOWN | 身边卡片 cell 相册条创建；types UNKNOWN |
| 4 | BDNearbyListCardCell | `heis_refreshAlbumStrip` | 0x75430 | UNKNOWN | 身边卡片 cell 相册条刷新；types UNKNOWN |
| 5 | NewKeyBoardPhotoView | `HeIsChatBackupTapped` | 0x79980 | UNKNOWN | 聊天备份按钮回调；types UNKNOWN |
| 6 | NewKeyBoardPhotoView | `HeIsChatRestoreTapped` | 0x79f14 | UNKNOWN | 聊天恢复按钮回调；types UNKNOWN |
| 7 | UIViewController | `heis_initFakeGPSTap` | 0x8745c | UNKNOWN | 见 §3.3：给任意 VC 的 view 加长按手势（kHeIsFakeGPSGesture） |
| 8 | UIViewController | `heis_handleFakeGPSTap:` | 0x8756c | UNKNOWN | 见 §3.3：长按开始时弹出 HeIsMapViewController 选址面板 |
| 9 | BDMineTransNavView | `heis_telegramTapped` | 0x8903c | UNKNOWN | 我的页导航 Telegram 入口回调；types UNKNOWN |
| 10 | HeIsNearbyNativeColumnCell | `layoutSubviews` | 0xbaf54 | v@: | 动态分配的新类（父类 BDNearbyGridCell），身边原生分栏 cell；types v@: |
| 11 | HeIsNearbyNativeColumnCell | `prepareForReuse` | 0xbb158 | v@: | 同上；types v@: |
| 12 | HeIsNearbyNativeColumnCell | `gridViewDidSelected:` | 0xbb22c | v@: | 同上；types v@:@ |
| 13 | HeIsNearbyNativeColumnCell | `removeLivingAnimation` | 0xbb494 | v@: | 同上；types v@: |

注：`HeIsNearbyNativeColumnCell` 是 Enhancer 在运行时用 `_objc_allocateClassPair`（调用点 0x77264）动态分配的新类，父类为 `BDNearbyGridCell`，4 个方法均有 types；其余 9 条 addMethod 的 types 是栈构造字符串，追踪器未解码，故记 UNKNOWN。

## §3 行为契约（按功能分组）+ 到 BluedHush 待实施项的映射

下面每条契约都注明证据等级。replacement 地址与 orig slot 均为 Enhancer dylib 内的 file offset（DIRECT，hook 追踪器解析 + 直接反汇编核对）。

### 3.1 防撤回 / 闪照改写（映射：BluedHush 047 防撤回、050 照片）

**GJIMSessionService `p_handlePushPackage:`（replacement 0x812ac，orig slot 0x173c88，实例方法）——DIRECT**

- 门禁 key：`HeIsNoRecallEnabled`（`boolForKey:`，cfstr 0x156dc0）。
- 撤回类型：messageType == 55（`cmp #0x37`）即撤回包，与 BluedHush 047 已证实结论一致。
- 还读两个闪照 key：`HeIsSnapImgToNormalEnabled`（0x156e40）、`HeIsSnapVideoToNormalEnabled`（0x156e60）。
- 流程：用 `gji_sessionTokenWithId:type:` 取会话 token，`gji_getAllMessagesWithToken:complete:` 取消息，用 `setMessageType:` / `setContents:` / `setMsgExtra:` / `removeObjectForKey:` / `setObject:forKey:` / `dictionary` / `mutableCopy` 改写 msgExtra，写入标记 `BLUEDHOOK_IS_FLASHTXT` 与 `BLUEDHOOK_VIDEO_URL`。
- **关键：它在两个位置（0x8175c、0x81814）调用 orig（slot 0x173c88）——撤回包是改写后交给 orig 处理，不是丢弃。** 与 BluedHush 047「type=55 分支跳过已确认的 orig 调用点」结论一致（Enhancer 是改写后调 orig，BluedHush 是跳过某 orig 调用点，机制细节不同，结果等价方向相同）。
- 辅助函数 0x59574：判断一个 id（sessionId / `from`）是否在缓存集合里，返回 BOOL（具体集合来源未深挖，见 §5）。

**GJIMMessageModel `initWithPushPackage:`（replacement 0x823b8，orig slot 0x173d08，实例方法）——DIRECT（登记）**

- 配合 p_handlePushPackage: 的消息改写；replacement 本体未逐条反汇编，细节 UNKNOWN（见 §5）。

**BluedFileCache `deleteFlashListFromFile`（replacement 0x82530，orig slot 0x173d28，类方法）——DIRECT**

- 读两个 helper：0xaefb4 = `boolForKey:@"HeIsSnapImgToNormalEnabled"`（0x156e40），0xaf018 = `boolForKey:@"HeIsSnapVideoToNormalEnabled"`（0x156e60）。
- **任一为真 → 直接 return，不调 orig（slot 0x173d28），闪照列表文件不删除 → 闪照/闪视频留存下来。**
- 两者都为假 → 尾调用 orig，正常删除。
- 这就是「闪照转正常」的底层：不是改闪照属性，而是阻止宿主删掉闪照文件。配合 `HeIsNativeConvertedSnapVideo`（已转码闪视频标记）与 `BLUEDHOOK_VIDEO_URL`（转码后视频地址）使用。

**映射到 BluedHush**：047 防撤回已有自有实现，Enhancer 的改写式路径可作对照（尤其 msgExtra 标记写法）；050 照片的「闪照转正常」可直接抄 deleteFlashListFromFile 的门禁逻辑（两个 key 任一开即拦截删除）；`BLUEDHOOK_VIDEO_URL` 是 BluedHush 缺失的标记，050 实施时需补。

### 3.2 视奸站 SpyStation（映射：BluedHush 052 视奸与访问）

**自有类 HeIsSpyStationView（UIView，91 方法，28 ivar）——DIRECT（元数据 + 部分反汇编）**

- 入口与 UI：`selectTab:`（多标签页）、`HeIsSpyToggleSortMenu` / `HeIsSpySetSortExpanded:completion:`（排序菜单）、`HeIsSpyToggleBackupMenu`（备份菜单）、`HeIsSpyToggleAddUserBar` / `HeIsSpySubmitUser` / `uidField`（按 UID 添加被视奸用户）、`HeIsSpyPickDistance:`（按距离筛选）、`spyAvatarTapped:`、`tableView:trailingSwipeActionsConfigurationForRowAtIndexPath:`（左滑操作）。
- 刷新循环（DIRECT，反汇编核对）：
  - `refreshSpyList`（0x2570c，227 条指令）：查 `localRefreshRunning`；结束下拉刷新头（`localRefreshHeader` 的 `endRefreshingWithCompletionBlock:`）；把 `HeIsSpyDisplayUsers` 拷贝给 `refreshUsers`；置 `refreshCursor`；`updateStatsLabel`；再派一个后台 block（`addOperationWithBlock:`），在 block 里做快照并调 `HeIsSpyRefreshNext`，最后调 `HeIsSpyFinishRefresh:`。
  - `HeIsSpyRefreshNext`（0x24eec，520 条指令）：按 `refreshCursor` 逐个取 `refreshUsers` 里的用户（`objectAtIndexedSubscript:` / `objectForKeyedSubscript:@"uid"`），取该用户当前资料（helper 0x47a0 + 网络/block 回调），`isEqual:` 比对后推进 `refreshCursor`，`updateStatsLabel`，`reloadSpyList`，递归调自身直到取完，最后调 `HeIsSpyFinishRefresh:`。
- 排序：`HeIsSpyRebuildSort`、`sortedSpyUsers`、`sortRows`、`sortChecks`、`HeIsSpyUpdateSortChecks`；排序方向 key `HeIsSpyDistanceDescending`（距离降序）。
- 缓存：`HeIsSpyGeoCache`（地理缓存）、`HeIsSpyLastRefresh`（上次刷新时间）、`HeIsSpyTrackedUsers`（被追踪用户列表）。
- 备份：HeIsSpyBackupHandler（`documentPicker:didPickDocumentsAtURLs:`、`finish`、`showMessage:`）——视奸数据可导出/恢复为文件。
- 开关 key：`HeIsSpyStationEnabled`。

**相关 hook（登记，行为未逐条分析）**：visitor 组 13 条（`BDProfile` 系 is_hide_last_operate / last_operate 等，`UserBasic` / `UserInformation` 的 `location` / `distance` / `last_operate` / `is_hide_distance` / `is_hide_last_operate` / `ip_location` 等，见 §2），用于拿被视奸用户的真实距离/位置/最后在线。

**映射到 BluedHush**：052 视奸与访问的直接参照。SpyStation 是独立 UIView 浮层（不是改宿主页面），刷新循环是「逐 UID 轮询 + 快照比对 + 排序重建」的结构；BluedHush 052 实施时可照此结构做，距离/位置数据来自 UserBasic/UserInformation 的 hook。

### 3.3 虚拟定位 / FakeGPS 点按（映射：BluedHush 051 定位与追踪、053 身边）

**门禁（DIRECT）**：`HeIsVirtualLocationEnabled`（0x156ec0）**与** `LocationSpoofingEnabled`（0x158f80）**同时为真**才欺骗。helper 0xa9764 = 前者，helper 0xa96f0 = 前者 AND 后者。

**CLLocation `coordinate`（replacement 0x86d70，orig slot 0x173f98）——DIRECT（逐条反汇编）**

```
门禁 helper 0xa96f0 为真：
    lat = [NSUserDefaults standardUserDefaults] doubleForKey:@"latitude"
    lng = ... doubleForKey:@"longitude"
    若 lat != 0 或 lng != 0：直接返回 (lat, lng)，不调 orig
    若 lat == 0 且 lng == 0：落到下面
否则 / 坐标为 (0,0)：
    obj = objc_getAssociatedObject(self, key)   // 该 CLLocation 实例是否挂了缓存坐标
    若 obj 存在：从它指向的全局取 (lat, lng) 返回
    若不存在：调 orig（slot 0x173f98），返回真实坐标
```

**CLLocationManager `startUpdatingLocation`（replacement 0x86ec8，orig slot 0x173fa8）——DIRECT（头部 + 关键路径反汇编）**

- 先把 self 加进一个全局 set（`_objc_sync_enter` / `_objc_sync_exit` 保护，helper 0xa97c8 取 set）。
- 门禁 helper 0xa96f0 为真 → 不启动真 GPS：就地构造一个假 CLLocation（helper 0xc41d4），查 delegate 是否响应 `locationManager:didUpdateLocations:`，响应则直接把假坐标数组递给 delegate。**即：调用方以为 GPS 开始工作了，实际收到的全是假坐标。**
- 门禁为假 → 走 orig（细节见 §5）。

**CLLocation `altitude`（replacement 0x86e6c，orig slot 0x173fa0）——DIRECT（登记）**

- 海拔欺骗入口；本体未逐条反汇编，细节 UNKNOWN（见 §5）。对应 key `AltitudeSpoofingEnabled` / `altitude`。

**其余定位 hook（登记）**：CLLocationManager `requestLocation`（0x8710c）、`location`（0x872ec）、`stopUpdatingLocation`（0x87354）；MessageLocationViewController 4 条（`p_startRegeoPOISearchWithLatitude:longitude:`、`tableView:didSelectRowAtIndexPath:`、`p_startPOIListSearchWithKeywords:`、`viewWillDisappear:`）；UserBasic `location` / `distance`（0x81c54 / 0x81d98）；UserInformation `location` / `distance` / `ip_location`（0x85b4c / 0x85c90 / 0x85fd0）。

**FakeGPS 点按（DIRECT，逐条反汇编）**

- `heis_initFakeGPSTap`（0x8745c，`_class_addMethod` 到 UIViewController）：先查 `_objc_getAssociatedObject` 是否已有手势（key `kHeIsFakeGPSGesture`）；没有则新建 `UILongPressGestureRecognizer`（`initWithTarget:action:`，action 为 `heis_handleFakeGPSTap:`），设 `minimumPressDuration` / `numberOfTouchesRequired` / `allowableMovement`，加到 `self.view` 上，再用 `_objc_setAssociatedObject` 存起来（防重复添加）。
- `heis_handleFakeGPSTap:`（0x8756c，`_class_addMethod` 到 UIViewController）：只响应手势状态 Began（`state == 1`）；`alloc_init` 一个 **HeIsMapViewController**（classref 0x170c58 → 类对象 0x172328 → class_ro 0x16a9a0 → 类名 HeIsMapViewController，DIRECT），`setModalPresentationStyle:0`（全屏），`presentViewController:animated:completion:` 弹出来。
- HeIsMapViewController（73 方法）：`handleLongPress:` 长按地图选点、`geocodeAddress:` 地址搜索、`showHistory` / `clearHistory` 历史记录、`locateRealButtonTapped:` 回到真实位置、`presentConfirmAlertWithAddress:` 确认选址、`locationSwitchChanged:` 位置模拟开关。**用的是系统 MKMapView（Apple 地图），不是高德地图**——与 BluedHush 051 的高德地图选址面板是两套实现，UI 层不能直接抄，门禁与坐标 key 可以抄。

**映射到 BluedHush**：051 虚拟定位的门禁与坐标 key 可直接抄（`HeIsVirtualLocationEnabled` AND `LocationSpoofingEnabled`，坐标读 `latitude` / `longitude`，海拔读 `altitude`）；注意 Enhancer 的欺骗在 **CoreLocation 系统层**（CLLocation / CLLocationManager），BluedHush 的虚拟定位在 **Blued 侧**（UserBasic / UserInformation 的 location/distance），层级不同（见 §4 末尾对比）；053 身边的距离重算依赖 UserBasic/UserInformation 的 location/distance hook。长按手势开选址面板的手法（associated object 防重复 + present 全屏 VC）可作 051 入口参照。

### 3.4 本地 VIP / 特权（映射：BluedHush 055 解锁）

**BDPrivilegeService `isHavingThePrivilege:`（replacement 0x85878，orig slot 0x173ea0，类方法）——DIRECT**

- `boolForKey:@"HeIsLocalVIPEnabled"` 或 `boolForKey:@"HeIsMapAvatarClearEnabled"` 任一为真 → 返回 YES（1），不调 orig；否则尾调用 orig。
- 两个 helper 均为 `[[NSUserDefaults standardUserDefaults] boolForKey:]` 包装（objc stub 0xc7bc0 = `boolForKey:`；local 0xd2580 = `standardUserDefaults` stub）。

**BDPrivilegeService `isHavingSomePrivilege`（replacement 0x858f0，orig slot 0x173ea8，类方法）——DIRECT**

- 同上结构，返回 1。

**BDProfile `vip_grade`（replacement 0x85490，orig slot 0x173e68，实例方法）——DIRECT**

- 返回 2；引用 cfstr `LoginData`；调 `_NSClassFromString` + `_objc_opt_isKindOfClass`。

**其余特权 hook（登记）**：BDPrivilegeService `needToBuyPrivilege:sender:`（0x8594c）；BDVIPPrivilegeConfigModel `is_global_view_secretly`（0x86108）；BDProfile `vip_exp_lvl`（0x85508）、`is_vip_annual`（0x85580）、`expire_type`（0x855f8）、`is_prohibit_chat_screenshot`（0x85670）。

**映射到 BluedHush**：055 解锁的参照。注意 Enhancer 的本地 VIP 是「特权查询返回 YES + 等级返回 2」的组合拳；BluedHush 的授权是 HushLicense 卡密（g_hushActivated 全局字节），两者机制不同——Enhancer 的做法只能作行为参照，不能直接移植为授权绕过（红线：不做授权绕过实现）。

### 3.5 保存 / 隐私相册 / 水印 / 截图（映射：BluedHush 050 照片、056 隐私）

**BDPhotoBrowserBasicCell `setAlbum_ban_save:`（replacement 0x6a62c，orig slot 0x173200）——DIRECT**

- 若 `boolForKey:@"HeIsUnblockAlbumSaveEnabled"` 为真 → 把 setter 参数强制为 0（`csel w2, wzr, w19, ne`）再尾调用 orig；否则原样透传。
- `setFeed_pic_ban_save:`（replacement 0x6a688，orig slot 0x173208）同款。

**与 BluedHush 的关键差异（DIRECT）**：**Enhancer hook 的是 SETTER，BluedHush hook 的是 GETTER**（`album_ban_save` / `feed_pic_ban_save` 读 `switch_watermark`）。两条路都能放行保存，但接线点不同；050 实施时以 BluedHush 原有设计为准，Enhancer 的 setter 写法只作对照。

**BDPhotoBrowserController `waterMarkText` / `setWaterMarkText:`（replacement 0x6a488 / 0x6a4ec，orig 0x1731e0 / 0x1731e8）——DIRECT（登记）**

- 水印文字的读写 hook，对应 key `HeIsNoWatermarkEnabled`。BluedHush 的 `switch_watermark` 同样管保存闸门（048-IMG-C/D 已证实），可对照。

**BDPersonPrivacyAlbumCollectView `privacy_photos_has_locked` / `setPrivacy_photos_has_locked:` / `updatePrivateAlbumWithUid:photos:hasMore:islock:isAccessOpen:picNums:`（replacement 0x69ff4 / 0x69f84 / 0x6a060）——DIRECT（登记）**

- 隐私相册锁状态 hook，对应 key `HeIsPrivacyAlbumEnabled`。

**BDProfile `is_prohibit_chat_screenshot`（replacement 0x85670，orig slot 0x173e88）——DIRECT（登记）**

- 聊天截图限制 hook，对应 key `HeIsNoChatScreenshotLimitEnabled`。

**BDPhotoBrowserVideoCell `layoutSubviews` / `prefetchVideoData:` / `setupVideoData:` / `startPlay`（replacement 0x82944 / 0x82984 / 0x82a08 / 0x82a8c）——DIRECT（登记）**

- 视频浏览 cell hook，与 `BLUEDHOOK_VIDEO_URL` / `HeIsNativeConvertedSnapVideo` 的闪视频转正常链路相关。

**映射到 BluedHush**：050 照片（保存闸门、闪照转正常、水印）、056 隐私（隐私相册、截图限制）的参照。注意 048-C1 已证实 BluedHush 的 Gallery 20 条 hook replacement 全 NULL、安装器只计数不安装；Enhancer 这几条是真实可用的 replacement，可作 050 实施轮的行为契约来源。

### 3.6 去广告 / SVGA / 开屏（映射：BluedHush 054 净化）

**AppDelegateModel `isNeedShowSplashAd`（replacement 0x6f3c8，orig slot 0x173578）——DIRECT**

- 返回 NO（0），开屏广告直接不展示。

**BDSVGAAnimationView 三条（DIRECT，逐条反汇编）**

- `startAnimation`（0x6b80c，orig 0x173318）、`playWithResource:bundle:completion:`（0x6b884，orig 0x173320）、`playWithURLString:completion:`（0x6b960，orig 0x173328）。
- 拦截条件：`HeIsNoChatBigEmojiEnabled` 开 **且** 响应链（`nextResponder` 逐级走，`object_getClass` + `class_getName` + `strncmp` 比对，helper 0xadca4）里含有 `BDMessageViewController`（23 字符）或 `PrivateChatViewController`（25 字符）。
- 拦截行为：`playWithResource:` / `playWithURLString:` 释放 retained 参数后直接 return，不播放；`startAnimation` 尾调用 `[self stopAnimation]`（objc stub 0xd2860）。
- **结论：这三条是「关闭聊天大表情动画」功能，不是无条件广告拦截。** 与 fkj 的 Blued 姐妹工程（同三条方法，拦截即直接 return 不播放）不同，Enhancer 加了聊天 VC 判定。054 设计表 #119–121 就是这三条（origImp 0x14d594 / 0x14d684 / 0x14d4b0），054/050 实施轮按此契约写 replacement；#97 BDMineSVGAFloatView **不在** Enhancer 的 hook 表里（DIRECT：485 条中无此条）。

**其余去广告 hook（登记）**：开屏组 21 条（ABU/CSJ/KS 闪屏适配器 `loadSplashAdWithSlotID:andParameter:`、ABUNativeAdsManager `loadAdData` / `loadAdDataWithCount:`、AppDelegateModel `isCanShowSplashForColdLaunch` / `isCanShowSplashForHotLaunch` / `p_p_getSplashAdvertisementForColdLaunch` / `p_splashAdsDealFinish`、Swift 竞价管理器 show_Blued_Splash_Image/Video、show_Pangle_Splash、show_GroMore_Splash 等）；身边广告组（BDNearbyMakeFriendPangleSelfExpressFeedAdTableViewCell `startLoadWithAdModel:originModel:containVC:isNeedRefresh:` 等）；`HeIsRemoveAllAdsEnabled` / `HeIsNoFloatingAdEnabled` / `HeIsNoLiveRecommendEnabled` / `HeIsNoNearbyBannerEnabled` / `HeIsNoPullRefreshAdEnabled` / `HeIsRemoveMineBannerEnabled` 等 key。

**映射到 BluedHush**：054 净化的直接参照。SVGA 三条的契约（聊天 VC 判定 + 不播放）已可直接用于 054/050 实施；开屏广告的 `isNeedShowSplashAd → NO` 是最简契约。

### 3.7 风控 / 设备 / 越狱检测（映射：BluedHush 058 风控与设备）

**BDJailbreakChecker `amIJailBroken`（replacement 0x7a124，orig slot 0x1739b0，类方法）——DIRECT**

- 返回 0（NO），越狱检测直接放行。

**其余风控 hook（登记，58 条 Jailbreak/Risk/Device 组）**：BDJailbreakChecker 14 条、DLJailbreakChecker 13 条、DLRiskInfo、DLSystemInfo、IrisdtApmCommonUtil、UIDevice `bd_isJailBreak` / `bd_isJailBreakNew`、ZXSDKUtils、BMapDeviceInfo、GTCDeviceUtils、EBAppLogDeviceHelper、BUDeviceHelper。另有 `HeIsDisablePluginDetectEnabled`（插件检测开关）。

**映射到 BluedHush**：058 风控与设备的参照。Enhancer 在越狱检测上是「全员返回 NO」的粗暴做法；BluedHush 的风控组（7 开关）需按自有设计接线，Enhancer 只提供「哪些类是检测入口」的清单。

### 3.8 其他功能组（登记为主，映射备查）

- **身边（053）**：Nearby 组 83 条（BDNearbyBViewController、BDNearbyListTableViewCell/CardCell、BDNearbyGridCell 系、HeIsNearbyNativeColumnCell 动态类、HeIsNearbyOnlineProjection/PrefetchPolicy/UIState），另有 `HeIsNearbyOnlineEnabled` / `HeIsNearbyColumnsEnabled` / `HeIsNearbyAlbumEnabled` / `HeIsRoleFilterEnabled` / `HeIsListRoleTagEnabled` / `HeIsShowRealDistanceEnabled` / `HeIsShowRealOnlineEnabled` / `HeIsShowRealIPLocationEnabled` 等 key。身边页虚拟定位见 §3.3。
- **聊天增强**：Chat/Message 组 81 条（BDMessageViewController 系、NewKeyBoardPhotoView、BDMessageRecentSendPhotoModel `isPorn` / `vertifyStatus` 等），另有 HeIsChatBackupTapped / HeIsChatRestoreTapped（聊天备份/恢复，NewKeyBoardPhotoView 上新增的方法）、HeIsNoChatBigEmojiEnabled、HeIsNoChatSafeTipEnabled、HeIsNoMsgSafetyTipEnabled、HeIsNoSensitivePhotoAlertEnabled、HeIsNoChatScreenshotLimitEnabled、HeIsWeChatTextBubbleEnabled、HeIsQuickNoteEnabled 等 key。
- **照片画廊（050）**：HeIsPhotoGalleryView（73 方法，搜索/排序/筛选/删除）、HeIsHistorySnapOverlay（56 方法，闪照历史浮层）、HeIsSnapPreviewController（QLPreviewController 子类，闪照预览）、HeIsAlbumViewerController、HeIsGalleryUserCell/Entry。key：`HeIsPhotoGalleryEnabled`、`HeIsPhotoGallerySortNewestFirst`、`HeIsShowHistorySnapEnabled`、`HeIsSnapSavedNotification`。
- **识图（HeIsPhotoIdentifyEnabled）**：HeIsIdentifyBrowser（70 方法，WebView 上传识图）、HeIsIdentifyTransport、HeIsIdentifySource、HeIsIdentifyInputGuard、HeIsIdentifySelection。key：`HeIsIdentify`、`HeIsPhotoIdentifyEnabled`。
- **翻牌 / 资料页**：HeIsFlipAvatarPage、HeIsFlipProfileView、HeIsFlipPhotoCarousel、HeIsFlipModeEnabled、HeIsProfileNoteBar、HeIsProfileNoteEnabled、HeIsEnhanceProfileEnabled、HeIsProfileBadge.*、HeIsListRoleTagEnabled。
- **悬浮窗 / 设置**：HeIsFloatingManager / HeIsFloatingController / HeIsFloatingWindow、HeIsFloatingSettingsEnabled、HeIsFloatingSettingsPosition、HeIsSettingsViewController、HeIsGlobalAuthorized、HeIsGlobalAuthCard、HeIsGlobalUserName。
- **直播 / Tab 栏 / 我的页**：Live 组 7 条、TabBar 组 2 条（`HeIsNoTabDiscoverEnabled` / `HeIsNoTabLiveEnabled`）、`HeIsRemoveMineVipEntryEnabled` / `HeIsRemoveMineWalletEnabled` / `HeIsRemoveMineServiceCardEnabled` / `HeIsRemoveHealthServiceCardEnabled` / `HeIsRemoveLiveServiceCardEnabled` / `HeIsRemoveOtherServiceCardEnabled` / `HeIsRemoveMineBannerEnabled`。
- **防检测**：`HeIsDisablePluginDetectEnabled`（插件检测开关）。

### 3.9 HeIs* 开关与 BluedHush 开关的对应总表（DIRECT：key 存在性；对应关系为映射建议，非已证实等价）

| HeIs* key | Enhancer 内含义（DIRECT：字符串 + 引用点） | BluedHush 对应项（映射建议） |
|---|---|---|
| HeIsSpyStationEnabled | 视奸站总开关 | 052 视奸与访问 |
| HeIsSpyTrackedUsers / HeIsSpyGeoCache / HeIsSpyDistanceDescending / HeIsSpyLastRefresh | 视奸用户列表 / 地理缓存 / 距离降序 / 上次刷新 | 052 |
| HeIsTrackActivated / HeIsTrackUserEnabled / HeIsTrackPhysicalEnabled / HeIsTrackPin | 追踪激活 / 按用户追踪 / 物理定位追踪 / 追踪钉 | 052（追踪） |
| HeIsVirtualLocationEnabled + LocationSpoofingEnabled | 虚拟定位总门禁（AND） | 051 定位与追踪 |
| HeIsLocalVIPEnabled / HeIsMapAvatarClearEnabled | 本地 VIP 门禁（OR，见 §3.4） | 055 解锁（行为参照，非授权绕过） |
| HeIsNoRecallEnabled | 防撤回门禁 | 047（已闭合，对照） |
| HeIsSnapImgToNormalEnabled / HeIsSnapVideoToNormalEnabled | 闪照/闪视频转正常门禁 | 050 照片 |
| HeIsNativeConvertedSnapVideo / BLUEDHOOK_VIDEO_URL | 已转码闪视频标记 / 地址 | 050（BluedHush 缺失的标记） |
| HeIsUnblockAlbumSaveEnabled | 强制保存门禁 | 050（BluedHush 用 switch_watermark 走 getter 路，见 §3.5 差异） |
| HeIsNoWatermarkEnabled | 去水印 | 050（switch_watermark 对照） |
| HeIsPrivacyAlbumEnabled | 隐私相册 | 056 隐私 |
| HeIsNoChatScreenshotLimitEnabled | 解除聊天截图限制 | 056 隐私 |
| HeIsNoChatBigEmojiEnabled | 关闭聊天大表情动画（SVGA 三条门禁） | 054 净化 |
| HeIsNoFloatingAdEnabled / HeIsRemoveAllAdsEnabled / HeIsNoLiveRecommendEnabled / HeIsNoNearbyBannerEnabled / HeIsNoPullRefreshAdEnabled | 去广告组 | 054 净化 |
| HeIsNoRecallEnabled（已列）/ HeIsDisablePluginDetectEnabled | 防撤回 / 防插件检测 | 047 / 058 |
| HeIsNearbyOnlineEnabled / HeIsNearbyColumnsEnabled / HeIsShowRealDistanceEnabled / HeIsShowRealOnlineEnabled / HeIsShowRealIPLocationEnabled | 身边在线 / 分栏 / 真实距离 / 真实在线 / 真实 IP 归属 | 053 身边 |
| HeIsPhotoGalleryEnabled / HeIsShowHistorySnapEnabled | 照片画廊 / 闪照历史 | 050 照片 |
| HeIsFloatingSettingsEnabled / HeIsFloatingSettingsPosition | 悬浮设置入口 | 入口与手势 |
| HeIsGlobalAuthorized | 全局授权标记 | 049 授权（仅标记存在性，不涉绕过） |
| 其余 HeIs* key（见 §1.2 全表） | 逐项含义见 §3.8 分组 | 按分组映射，细节 UNKNOWN 的记入 §5 |

## §4 FakeGPS 清单与契约

### 4.1 基线与自有类（DIRECT）

- 文件：FakeGPS.dylib，160,947 B，SHA-256 aad0e39a15cf9f978e7684584ffc5984efcc3e3004f51543507554ca6c905ad1，arm64e，com.icraze.gtatracker。
- 自有类 1 个：**MapViewController**（UIViewController 子类），85 个实例方法，19 个 ivar。无自有 hook 目标类之外的类。
- hook API：只有 `_MSHookMessageEx`；另用 `_class_addMethod` 注入 2 个方法。
- MapViewController 方法（DIRECT，元数据）：`viewDidLoad`、`viewDidAppear:`、`setupMapView`、`setupSwitchControls`、`setupSearchBar`、`setupActionControls`、`setupInfoCard`、`setupConfirmButton`、`setupGestures`、`confirmLocation`、`handleLongPress:`、`showManualInput`、`showManualAltitudeInput`、`showHistory`、`performGeocodeWithText:`、`searchBarSearchButtonClicked:` / `textDidChange:`、`locationManager:didUpdateLocations:` / `didChangeAuthorizationStatus:`、`locationSwitchChanged:`、`altitudeSwitchChanged:`、`isValidCoordinate:lng:`、`isValidAltitude:`、`showAlertWithTitle:message:`、`closeButtonTapped:`、`segmentAction:`、`toggleMapType`、`checkLocationAuthorization` 等；属性：`mapView`（MKMapView，Apple 地图）、`locationManager`、`geocoder`、`searchBar`、`suggestionTableView`、`locationHistory`、`locationSwitch` / `altitudeSwitch`、`confirmButton`、`trackingButton`、`mapTypeButton`、`locationLabel` / `altitudeLabel`。
- UserDefaults key（DIRECT，cstrings/cfstrings）：`LocationSpoofingEnabled`、`latitude`、`longitude`、`AltitudeSpoofingEnabled`、`altitude`、`LocationHistory`；通知：`LocationSpoofingChanged`、`AltitudeSpoofingChanged`。

### 4.2 hook 清单（5 条 MSHookMessageEx + 2 条 class_addMethod，全部解析成功）

| # | 方式 | 类 | 方法 | replacement | orig slot |
|---|---|---|---|---|---|
| 1 | MSHookMessageEx | CLLocation | `coordinate` | 0x62fc | 0x1a6b0 |
| 2 | MSHookMessageEx | CLLocation | `altitude` | 0x6578 | 0x1a6b8 |
| 3 | MSHookMessageEx | CLLocation | `verticalAccuracy` | 0x6778 | 0x1a6c0 |
| 4 | MSHookMessageEx | CLLocationManager | `startUpdatingLocation` | 0x68b0 | 0x1a6c8 |
| 5 | MSHookMessageEx | UIViewController | `viewDidLoad` | 0x6ce4 | 0x1a6d0 |
| 6 | class_addMethod | UIViewController | `initTapGess` | 0x6d20 | —（新方法，types `v@:`） |
| 7 | class_addMethod | UIViewController | `handleDoubleTaps:` | 0x6df4 | —（新方法，types `v@:@`） |

### 4.3 行为契约（DIRECT，逐条反汇编核对）

**CLLocation `coordinate`（0x62fc，159 条指令）**

```
defaults = [NSUserDefaults standardUserDefaults]
enabled = [defaults objectForKey:@"LocationSpoofingEnabled"] boolValue
若 enabled == 0：调 orig，返回真实坐标
latObj = [defaults objectForKey:@"latitude"]
lngObj = [defaults objectForKey:@"longitude"]
若 latObj 或 lngObj 不是 NSNumber（isKindOfClass: 检查）：
    NSLog(@"[Spoofing] Invalid coordinates type in UserDefaults.")
    调 orig，返回真实坐标
lat = [latObj doubleValue]；lng = [lngObj doubleValue]
若 |lat| <= 1e-6 且 |lng| <= 1e-6（即坐标约为 (0,0)）：
    NSLog(@"[Spoofing] Invalid coordinates detected, returning original.")
    调 orig，返回真实坐标
否则：直接返回 (lat, lng)，不调 orig
```

**CLLocation `altitude`（0x6578，128 条指令）**

- 同款结构，门禁 key 为 `AltitudeSpoofingEnabled`，坐标 key 为 `altitude`；类型非法时 NSLog `@"[Spoofing] Invalid altitude type in UserDefaults."`，值非法时 NSLog `@"[Spoofing] Invalid altitude detected, returning original."`，两种情况都调 orig 返回真实海拔；合法时返回 UserDefaults 的 altitude。

**CLLocation `verticalAccuracy`（0x6778，78 条指令）**

- 门禁 key `AltitudeSpoofingEnabled`；用 `_arc4random_uniform` 把返回的垂直精度随机化（让假海拔看起来像真实 GPS 的抖动值）。细节（随机范围）未逐条核对，见 §5。

**CLLocationManager `startUpdatingLocation`（0x68b0，269 条指令）**

```
processName = [[NSProcessInfo processInfo] processName]
excluded = @[@"WeChat", @"滴滴代驾司机"]   // CFString：0x14460 "WeChat"、0x14480 "滴滴代驾司机"（UTF-16LE）
若 [excluded containsObject:processName]：调 orig（这两个进程不欺骗），返回
defaults 读 LocationSpoofingEnabled / latitude / longitude，NSNumber 类型校验；
非法 → NSLog(@"[LocationSpoofing] Invalid coordinates type in UserDefaults.") 或
        NSLog(@"[LocationSpoofing] Invalid coordinates detected, skipping spoofing.")，跳过欺骗
合法 → [[CLLocation alloc] initWithLatitude:longitude:] 造假 CLLocation，
       包进 NSArray，dispatch_async 后调 delegate 的 locationManager:didUpdateLocations:
       （先查 respondsToSelector:）。即：不启动真 GPS，直接给 delegate 喂假位置。
```

**UIViewController `viewDidLoad`（0x6ce4，15 条指令）**

- 调新增方法 `initTapGess`，再尾调用 orig（slot 0x1a6d0）。即：每个 VC 加载时都挂上双击手势。

**UIViewController `initTapGess`（0x6d20，53 条指令，新方法）**

- 新建 `UITapGestureRecognizer`（`initWithTarget:action:`，action 为 `handleDoubleTaps:`），设 `numberOfTapsRequired:` / `numberOfTouchesRequired:`，加到 `self.view` 上。

**UIViewController `handleDoubleTaps:`（0x6df4，144 条指令，新方法）**

- 双击任意 VC 的 view → 新建 MapViewController，包进 UINavigationController（`initWithRootViewController:`），`setModalPresentationStyle:` 后 `presentViewController:animated:completion:` 全屏弹出选址面板；用户在面板里确认位置后，经 `locationManager:didUpdateLocations:`（先查 `respondsToSelector:`）把假坐标推给 delegate。

### 4.4 与 BluedHush 051 虚拟定位的层级差异（一句结论）

**FakeGPS 在 CoreLocation 系统层欺骗（hook CLLocation / CLLocationManager，全系统所有 App 生效，WeChat 与滴滴代驾司机除外），BluedHush 051 在 Blued 应用层欺骗（hook UserBasic / UserInformation 的 location/distance，只改 Blued 界面里显示的距离与位置，不动系统定位）。**

补充对照（DIRECT）：Enhancer 的虚拟定位与 FakeGPS 共用同一套 UserDefaults key（`LocationSpoofingEnabled` / `latitude` / `longitude` / `AltitudeSpoofingEnabled` / `altitude`）和同一套门禁逻辑，只是 Enhancer 多了一层 `HeIsVirtualLocationEnabled` 总开关，且 Enhancer 的选址面板是 HeIsMapViewController（长按手势触发），FakeGPS 的是 MapViewController（双击手势触发）；两者都用 Apple 地图（MKMapView），BluedHush 051 用的是高德地图选址面板。

## §5 未闭合项清单

以下均为 UNKNOWN，不得猜补；需后续任务轮（或 050/051/052/053/054/055/058 实施轮）补证。

1. **hook 目标 types**：485 条 Enhancer hook + 5 条 FakeGPS hook 的宿主方法 types 全部 UNKNOWN。本机无宿主 Blued 7.50.3 脱壳二进制的 ObjC 元数据（`objc_meta.txt` 不在本地）。050 实施轮需按 048-C1 的办法（宿主 class_ro 方法表逐条核对）补 types；未确认前禁止猜填、禁止纳入 hook。
2. **Enhancer 未逐条反汇编的 replacement**：除 §3 逐条写明的约 25 条外，其余约 460 条只登记了 class/selector/replacement/orig slot，行为 UNKNOWN。重点待补（按 BluedHush P2 排序）：Nearby 组 83 条（053）、Chat/Message 组 81 条、风控组 58 条（058）、开屏组 21 条（054）、Visitor 组 13 条（052）、Setting 组 9 条、Live 组 7 条。
3. **GJIMMessageModel `initWithPushPackage:`（0x823b8）**：本体未反汇编，改写细节 UNKNOWN。
4. **CLLocation `altitude`（Enhancer 0x86e6c）**：本体未逐条反汇编，海拔欺骗细节 UNKNOWN（FakeGPS 的同名方法已证实，可作对照）。
5. **CLLocationManager `requestLocation` / `location` / `stopUpdatingLocation`（Enhancer 0x8710c / 0x872ec / 0x87354）**：本体未反汇编，UNKNOWN。
6. **CSJSplashAd `loadAdData`（0x6f144）**：只确认 27 条指令尾调用路径（调 local 0xaf834），拦截与否 UNKNOWN。
7. **FakeGPS `verticalAccuracy`（0x6778）**：随机化范围未逐条核对，UNKNOWN。
8. **Enhancer `p_handlePushPackage:` 的 helper 0x59574**：只确认「判断 id 是否在缓存集合里返回 BOOL」，集合来源与内容 UNKNOWN。
9. **Enhancer CLLocationManager `startUpdatingLocation` 门禁为假时的路径**：只确认门禁为真时喂假坐标；门禁为假是否直接走 orig、是否仍把 self 加进 set，细节未逐条核对，UNKNOWN。
10. **9 条 `_class_addMethod` 的 types**：BDNearbyListTableViewCell / BDNearbyListCardCell / NewKeyBoardPhotoView / BDMineTransNavView 上的 9 条新方法 types 是栈构造字符串，追踪器未解码，UNKNOWN（HeIsNearbyNativeColumnCell 的 4 条 types 已确认：`v@:` / `v@:` / `v@:@` / `v@:`）。
11. **SpyStation 刷新循环的网络层**：`HeIsSpyRefreshNext` 里调 helper 0x47a0 + block 回调取用户资料，具体请求（URL/参数/鉴权）未追踪，UNKNOWN；TrackHelper 的 `HeIsTrackRequest:` 已确认走 `https://social.irisgw.cn` + BDBCSignRequestSigner 签名，但各调用点的具体 path/body 未逐条列出，UNKNOWN。
12. **HeIs* key 与开关的逐项行为**：除 §3 写明的约 20 个 key 外，其余约 97 个 key 只确认「存在于字符串表」，各自控制哪条 hook、默认值是什么，UNKNOWN。不得按 key 名猜行为。
13. **BluedEnhancer 设置面板的开关默认值**：HeIsSettingsViewController 的开关初始值未从二进制中提取（NSUserDefaults 默认值注册点未定位），UNKNOWN。
14. **FakeGPS 的 MapViewController 细节**：85 个方法只列了清单，未逐个反汇编；`isValidCoordinate:lng:` / `isValidAltitude:` 的校验阈值未核对（与 §4.3 的 hook 层校验是两套逻辑），UNKNOWN。
15. **FakeTools.dylib（xuuz，17 MB）**：本次任务范围外，未抽取。价值集中在 058 风控/设备指纹一组（IDFA/UDID/机型伪造点），后续另立任务。
16. **老师 2026-12-05 02:02 上传的 4 份新资料**（Blued.zip、Blued-460860a1.zip、com.eric.bluedhook deb、bluedset.dylib 单独文件）：本次任务范围外，只读了清单，未解压深查，留待后续任务。
17. **沙盒偏好文件 `~/workspace/tanta-clone/bluedhush-sandbox-data/Preferences/03-blued-related/com.heis.bluedenhancer.plist`**：本次未读，可作 HeIs* key/默认值的旁证，后续任务可读。
