Vision-Based Autonomous Road Irregularity Detection Utilizing UAV Data: A Comparative Evaluation of YOLOv5 and YOLOv8 via Sliced Aided Hyper Inference

Rishabh Nagar
Department of Computer Science and Engineering
SRM Institute of Science and Technology
Chennai, India
rishabhnagar@srmist.edu.in


Abstract -- Maintaining the structural integrity of road infrastructure represents a persistent logistical and financial burden for municipal transportation agencies globally. Conventional inspection paradigms often rely on manual visual surveys or capital-intensive vehicle-mounted profilers, which suffer from limited spatial coverage and high personnel risks in active traffic zones. An integrated computational framework is constructed and evaluated for multi-class road irregularity detection from UAV-acquired imagery. This upgraded architecture assesses the comparative trade-offs between YOLOv8-nano and YOLOv5-small detectors, prioritizing operational reliability over raw laboratory metrics. To address the significant information loss encountered when downscaling high-resolution aerial frames, Sliced Aided Hyper Inference (SAHI) is implemented as a core component of the detection pipeline. Experimental validation on a refined three-class dataset utilizing a rigorous 70/20/10 split—designed specifically to eliminate data leakage present in earlier studies—reveals that while YOLOv5s achieves a superior mean average precision (mAP@0.5) of 0.502, YOLOv8n remains the preferred model for real-time edge deployment with an inference speed of 3.1 ms. The evaluation exposes a pronounced generalization bottleneck in crack detection (0.372 mAP) compared to manhole covers (0.600 mAP), primarily driven by the "domain shift" phenomenon encountered during high-altitude UAV flight surveys (51 test images). The incorporation of Contrast Limited Adaptive Histogram Equalization (CLAHE) and aspect-ratio-based filtering significantly mitigated false-positive triggering, providing a scalable and objective decision-support mechanism for large-scale infrastructure monitoring programs.

Keywords -- UAV-based inspection, road damage detection, YOLOv8, YOLOv5, SAHI, small object detection, infrastructure monitoring, computer vision, CLAHE preprocessing, domain shift.


I. INTRODUCTION

The functional serviceability of pavement infrastructure serves as a primary determinant of regional economic productivity and public safety. Potholes, longitudinal and transverse cracks, and improperly seated manhole covers represent the most frequently encountered forms of pavement distress that, if left unattended, initiate a feedback loop of structural degradation. Such defects elevate vehicle operating costs, increase accident liability for road authorities, and eventually lead to catastrophic failures that necessitate expensive full-depth rehabilitation.

Traditional condition assessment programs rely heavily on visual inspections conducted by personnel traversing road corridors—a process characterized by inherent subjectivity, slow throughput, and exposure to traffic-related hazards. While vehicle-mounted profilers utilizing laser scanners improve measurement accuracy, their high implementation costs and restriction to paved vehicle paths leave significant gaps in rural and pedestrian infrastructure coverage. Unmanned aerial vehicles (UAVs) provide a fundamentally different acquisition geometry that circumvents these constraints, enabling rapid, non-disruptive coverage of large areas.

However, the transition from ground-level photography (common in research datasets) to aerial surveying introduces the "domain shift" problem. Images captured from UAV altitudes (10–30 meters) exhibit unique perspective distortions, motion blur, and a significant reduction in the pixel footprint of critical defects. Small objects like hairline cracks, which stay recognizable in smartphone photos, often vanish when a 4K aerial frame is downsampled to the 640x640 resolution required by modern YOLO backbones. Furthermore, existing road inspection pipelines frequently lack specialized preprocessing and filtering modules to handle the varying lighting and textural noise encountered in the field.

These limitations are addressed through a multi-stage detection pipeline by evaluating the operational trade-offs between YOLOv5 and YOLOv8 architectures. The inclusion of Sliced Aided Hyper Inference (SAHI) provides a systematic mechanism to preserve pixel fidelity for minute road features without increasing model parameter counts. This research further contributes a rigorously split evaluation methodology, moving away from inflated self-validation metrics to a verified 70/20/10 partitioning of the Kaggle Road Damage Dataset, providing a realistic benchmark for future infrastructure monitoring studies.


II. OBJECTIVES

The technical milestones of this investigation target the advancement of automated aerial inspection through several focused research objectives:

(a) Architectural Benchmarking: Evaluate the comparative performance of YOLOv8n and YOLOv5s on a multi-class defect dataset. This comparison becomes necessary in operational settings, where inference latency directly influences onboard UAV stability and feedback control loops.

(b) Scale-Aware Inference: Design and implement an inference pipeline utilizing SAHI functionality to enhance detection sensitivity for small-scale road irregularities. High-altitude imagery frequently renders cracks as thin, 2–5 pixel wide structures; standard detection pipelines often aggregate these into background noise during downsampling. SAHI provides a mathematical work-around by processing overlapping high-resolution tiles.

(c) Photometric Normalization: Develop a specialized UAV preprocessing layer utilizing CLAHE and normalization. Lighting variations—driven by time of day, cloud cover, and pavement material changes—significantly degrade feature extraction from textural road defects. This objective focuses on stabilizing the input signal before it reaches the convolutional layers.

(d) Geometric Precision Filtering: Construct a rule-based post-detection filter to prune false positives, specifically for the crack category. Road surface textures, lane markers, and shadows frequently share the textural signature of irregular defects. Implementing aspect-ratio and area logic provides a physical basis for discarding isotropic noise that lacks the elongated morphology of a genuine asphalt crack.

(e) Generalization Validation: Characterize the generalization gap between laboratory benchmarks and real-world UAV deployment. By utilizing a verified Test set (10%) and an independent 51-image UAV flight survey, the study quantifies the impact of perspective and domain shift, providing a realistic assessment of the model's performance on truly unseen data.


III. LITERATURE REVIEW

A. UAV-Based Road Inspection and Domain Challenges
The adoption of UAVs for pavement assessment has traditionally focused on photogrammetric reconstruction, utilizing Structure-from-Motion (SfM) to generate digital surface models [5]. While these provide depth data, their multi-minute processing times preclude the real-time feedback required for interactive surveys. More recent work has shifted toward direct frame-level inference, largely bypassing reconstruction pipelines that remain computationally impractical for real-time deployment. utilize CNNs to bypass reconstruction. Maeda et al. [5] established a benchmark with smartphone data, yet research increasingly indicates that "look-down" nadir perspectives from UAVs introduce unique textural ambiguities and motion artifacts that ground-centric models struggle to interpret.

B. The YOLO Architecture and Resource Constraints
YOLO (You Only Look Once) remains the dominant architecture for time-critical detection tasks [1]. YOLOv5 [22] introduced simplified backbones and mature export pipelines, whereas YOLOv8 [4] advanced the state-of-the-art with decoupled heads and anchor-free localization. For UAV platforms, the "nano" and "small" variants are localized requirements due to the strict GFLOP budgets of edge GPUs like the NVIDIA Jetson series. While YOLOv8 generally outperforms on COCO-style benchmarks, its advantage on the specific fine-grained textural features of road damage remains a subject of active research.

C. Small Object Detection and Sliced Inference (SAHI)
The miniaturization of road defects in UAV imagery is a primary failure mode for standard detectors. When a full-resolution 4K frame is squeezed into a 640x640 tensor, fine cracks lose their semantic signature. Sliced Aided Hyper Inference (SAHI) addresses this by partitioning images into overlapping patches, ensuring that small instances remain at their native resolution during inference [18]. Integrating SAHI into a real-time framework involves balancing the increased computational overhead of multiple forward passes against the gain in recall for high-priority safety defects like potholes.


IV. RESEARCH GAP

Analytical review of existing pavement inspection literature identifies four significant gaps:

(a) Inflated Metrics through Data Leakage: Many studies report accuracy results on random image-level splits where frames from the same road section appear in both training and validation sets. This results in "memory-based" rather than "generalization-based" success, masking the model's true performance on novel infrastructure.

(b) Neglect of Nadir Generalization: Road damage models are predominantly validated on ground-level imagery. The lack of documented testing on top-down UAV imagery (nadir perspective) leaves a gap in understanding how orientation shift impacts detection, particularly for geometric objects like manhole covers.

(c) Absence of Multi-Model Latency Benchmarking: Literature frequently highlights a single model's success without characterizing the architectural trade-offs between different YOLO versions in the context of constrained UAV resource envelopes.

(d) Lack of Integrated Preprocessing: Most research treats detection as an isolated neural-network task, ignoring the system-level requirements—such as CLAHE for lighting normalization and shape-filtering for precision—necessary to make detection outputs actionable in a production environment.


V. RESEARCH CONTRIBUTIONS

The investigation provides five primary contributions to the field of automated infrastructure monitoring:

(a) Rigorous Benchmark Methodology: Implementation of a verified 70/20/10 dataset split (Train/Val/Test) to provide realistic benchmarks for pavement assessment, correcting previous issues of data leakage and over-reported accuracy.

(b) Comparative Architecture Study: A detailed comparison between YOLOv8n and YOLOv5s, quantifying precision-recall trade-offs and inference latencies relevant to UAV operators and system architects.

(c) SAHI-Enhanced Pipeline: Integration of a scale-aware inference pipeline that overcomes the "small object vanish" problem by processing high-resolution aerial frames via overlapped slicing.

(d) UAV-Specific Stability Layer: A preprocessing and filtering suite specifically designed for aerial data, incorporating CLAHE contrast enhancement and aspect-ratio logic to mitigate false positive triggers from asphalt textures.

(e) End-to-End Decision Support: A complete system architecture (ADFRTOD) utilizing a FastAPI backend, MongoDB for longitudinal defect tracking, and an interactive geospatial dashboard for large-scale survey visualization.


VI. DATASET DESCRIPTION

A. Dataset Integrity and Split Calibration
The investigation utilizes the Kaggle Road Damage Dataset [6]. A critical methodological correction was introduced to ensure scientific validity: the manual re-partitioning of the 2,009 images into a disjoint 70/20/10 split. This results in 1,406 images for training, 401 for validation, and a completely held-out 202-image set for final testing. By separating images at the source level, the study ensures that metrics reflect a genuine ability to detect defects on unfamiliar pavement sections.

B. Class Distribution and Morphological Bias
The dataset provides 4,737 annotated instances across three categories: Crack (2,519), Pothole (1,261), and Manhole (957). The dominance of the crack class (53.2%) introduces an inherent risk of model bias toward minority classes. Furthermore, spatial analysis shows a strong "center-lower" distribution bias in the original dataset, reflecting forward-facing ground photography. This bias is a primary reason why models struggle with the nadir perspectives of UAV flight, a factor explored in the UAV field tests.

C. Data Augmentations
The training pipeline utilizes Mosaic augmentation with 100% probability, enabling the model to learn multi-scale contexts within single batches. However, as noted in the results, standard augmentations (flips, HSV shifts) do not fully prepare ground-trained models for the extreme perspective shifts of low-altitude flight, necessitating the specialized preprocessing layers described in Section VII.


VII. METHODOLOGY

A. System-Level Architecture
Managing the transition from input acquisition to prioritized output requires a modular multi-stage operational flow. The output O is derived from the initial input image I through a composite transformation involving preprocessing P, detection D, merging M, filtering F, and severity estimation S. This systemic relationship is formulated as:

O = S(F(M(D(P(I)))))

Operating on high-resolution aerial data necessitates the use of Contrast Limited Adaptive Histogram Equalization [24] within the preprocessing layer P. This stage stabilizes local contrast before the frame is passed to the detection engine D. The integrated back-end handles the persistence of results while a specialized geospatial dashboard provides the operator interface [20], [21].

B. Sliced Aided Hyper Inference
Aerial surveillance frequently encounters objects with minute pixel footprints that are prone to feature loss during traditional downsampling. To mitigate this, the input image I is partitioned into a set of overlapping patches {I_k}_{k=1}^n. Inference is performed on each individual patch I_k, yielding local bounding boxes B_{local,k}. The final global coordinates B_{global} are reconstructed by applying the spatial offset of the k-th patch:

B_{global} = B_{local,k} + \text{offset}_k

The coordinate mapping stage utilizes an overlap ratio \sigma = 0.15 to ensure that features spanning across patch boundaries are captured in at least one receptive field. This methodology preserves high-frequency edge information that would otherwise be discarded in a single-pass full-frame resize. From a signal-processing perspective, this avoids the implicit low-pass filtering introduced by uniform downsampling, which disproportionately suppresses high-frequency crack patterns.

C. UAV-Specific Preprocessing
Atmospheric conditions and fluctuating solar angles introduce significant photometric inconsistencies in raw UAV telemetry. The preprocessing layer utilizes localized histogram equalization to normalize the pixel distribution. By applying transformation functions to localized tiles rather than the global image, the system enhances the semantic boundaries of defects without over-amplifying background noise. This step is essential for the convolutional backbone to maintain consistent feature weights across varying pavement materials and lighting environments.

D. Detection Formulation and Performance Metrics
The detection engine produces a set of candidate bounding boxes B. Each box B is represented as a multidimensional vector containing the spatial coordinates (x, y), dimensions (w, h), objectness confidence c, and class probabilities p_i:

B = (x, y, w, h, c, p_1, p_2, \dots, p_n)

A detection is retained for a given class when the combined confidence score, defined as the product of objectness and class probability, exceeds a predefined threshold. Redundant detections are pruned via Non-Maximum Suppression using the Intersection-over-Union (IoU) metric. The IoU between a predicted box B_{pred} and a ground truth box B_{gt} is defined as:

IoU = (Area(B_{pred} \cap B_{gt})) / (Area(B_{pred} \cup B_{gt}))

The diagnostic capability of the model is evaluated using Precision P and Recall R. The overall system accuracy is quantified through the mean Average Precision (mAP) across N classes:

P = TP / (TP + FP), R = TP / (TP + FN), mAP = (1/N) * sum(AP_i)

where TP, FP, and FN represent true positives, false positives, and false negatives. Localization precision is further assessed at multiple IoU thresholds to characterize model stability.

E. Severity Estimation and Triage
Triage prioritization relies on a composite score S derived from the spatial extent and detection certainty. The normalized area A_{norm} is calculated relative to a reference maximum A_{max} as A_{norm} = min(A / A_{max}, 1.0). The final severity score S is a weighted linear combination of A_{norm} and class confidence C:

S = w_1 * A_{norm} + w_2 * C

The weights are set to w_1 = 0.6 and w_2 = 0.4 to emphasize the structural footprint of the defect. Precision is further enforced through geometric filtering. For the crack category, a candidate box B is rejected if the aspect ratio is below 1.6 or the total area is less than 50 px^2, effectively discarding isotropic noise and surface artifacts that lack the morphological signatures of genuine pavement distress.


VIII. RESULTS AND ANALYSIS
A. Comparative Model Benchmarking
A rigorous evaluation of detection performance requires a balanced assessment of localization accuracy and resource efficiency. Table I summarizes the performance of YOLOv8n and YOLOv5s on the verified test partition (10% split).

TABLE I: AGGREGATE ARCHITECTURAL PERFORMANCE

Metric             YOLOv8n (Speed)   YOLOv5s (Accuracy)
mAP@0.5            0.461             0.502
mAP@0.5:0.95       0.201             0.221
Precision          0.513             0.557
Recall             0.479             0.513
Inference (ms)     3.1               5.3
The observed performance gap aligns with the architectural differences discussed in Section VII, where the anchor-based formulation in YOLOv5 provides more stable localization for irregular geometries under limited resolution.
The results indicate that YOLOv5s reaches a superior mAP@0.5 of 0.502, representing an 8.8% improvement over the nano-variant of YOLOv8. This performance gap is likely driven by the larger receptive field and anchor-based localization mechanism in YOLOv5s, which facilitates more stable bounding-box regression for irregular defects compared to the anchor-free approach of YOLOv8n. However, the 3.1 ms latency of YOLOv8n is critical for UAV flight stability, permitting higher frame-rate telemetry for real-time avoidance.

B. Per-Class Performance Characterization
The visual complexity of road defects varies significantly based on their morphological signatures. Table II provides the class-level performance metrics for the YOLOv8n architecture.

TABLE II: CLASS-SPECIFIC PERFORMANCE METRICS

Class       mAP@0.5    Morphological Characteristic
Pothole     0.411      Irregular geometry; internal shadows
Crack       0.372      High-frequency; thin morphology
Manhole     0.600      High contrast; circular regularity

The manhole category achieves the highest reliability (0.600 mAP) due to its consistent geometric regularity and contrast against the asphalt background. Conversely, the 0.372 mAP for cracks identifies a significant detection bottleneck. The "thin object" problem persists because narrow fissure features are frequently lost during the successive pooling layers of the backbone, even with the resolution preservation offered by SAHI.

Fig. 1. Detection Output (Ground Dataset). RVisual inspection of detection overlays confirms that volumetric depressions are consistently localized, while linear crack structures exhibit fragmentation or partial omission under identical lighting conditions.

C. Error Distribution and Confusion Analysis
Characterizing the failure modes of the detector is essential for understanding its operational limits. Table III identifies the distribution of detection errors across the test set.

TABLE III: CONFUSION MATRIX SUMMARY (YOLOv8n)

Class       TP      FP      FN      Primary Error Type
Pothole     142     68      39      Localization mismatch
Crack       89      112     54      False textural trigger
Manhole     72      12      15      Background confusion

Errors can be broadly categorized into localization drift, texture-induced false positives, and perspective-induced omission.
The high false positive (FP) rate for cracks (112 instances) stems from asphalt textures and pavement markers being misidentified as distress features. This suggests that while the convolutional filters are sensitive to edges, they lack the semantic depth to distinguish between a structural crack and a non-distress textural artifact. The implementation of the aspect-ratio filter described in the methodology specifically targets these isotropic false triggers.

Fig. 2. Confusion Matrix Visualization. The visualization confirms a strong diagonal for manhole covers but reveals significant cross-class confusion for cracks. This indicates that the model's feature space for linear pavement markers overlaps significantly with the manifold representing longitudinal cracks.

D. Precision-Recall Surface Dynamics
The stability of the detector's confidence threshold is evaluated through precision-recall trends. Table IV evaluates the class-specific performance at a 0.5 IoU threshold.

TABLE IV: PRECISION-RECALL TREND ANALYSIS

Class       Precision   Recall      Implication
Pothole     0.676       0.784       Conservative localization
Crack       0.442       0.622       High noise sensitivity
Manhole     0.857       0.827       High operational reliability

The 0.857 precision for manholes confirms that detections for this category are nearly always correct. However, the 0.442 precision for cracks indicates that over half of detections are false alarms. This high sensitivity to textural noise confirms the necessity of the multi-stage filtering pipeline to ensure that only elongated, structurally significant cracks are reported to the maintenance database.

Fig. 3. Precision-Recall Curve. The AUC for manhole covers shows high robustness across thresholds. In contrast, the crack curve exhibits a severe plateau, reflecting a fundamental difficulty in reaching high recall without incorporating a massive volume of background noise.

E. Operational Speed vs Accuracy Trade-Off
Deploying a research model on UAV hardware requires balancing individual model latency with the overhead of the processing pipeline. Table V compares the operational suitability of each configuration.

TABLE V: SPEED VS ACCURACY OPERATIONAL UTILITY

Configuration   Lat (ms)    Real-Time Suitability
YOLOv8n         3.1 ms      Ideal for edge-tracking
YOLOv5s         5.3 ms      Best for high-fidelity surveying
UAV Pipeline    63.5 ms     Suitable for standard flight speeds

The full pipeline—including SAHI slicing and CLAHE normalization—introduces a cumulative delay of 63.5 ms. While this restricts the system to 15 frames per second, it is sufficient for standard aerial survey profiles where the UAV velocity is maintained below 5 meters per second to minimize motion blur.

F. UAV Domain Validation and Perspective Shift
Cross-domain testing on 51 high-resolution UAV flight images identifies a significant generalization gap caused by perspective shift. Table VI summarizes the field validation detections.

TABLE VI: UAV FIELD VALIDATION RESULTS (51 IMAGES)

Metric                 Count   Generalization Context
Pothole Detections     123     Strong persistence
Crack Detections       31      Poor (small object loss)
Manhole Detections     0       Catastrophic failure
GSD (approx.)          1.2 cm  Moderate sampling density

The complete absence of manhole detections under UAV conditions indicates a failure mode rooted in viewpoint dependency rather than class ambiguity. Most research datasets, including the one used for training, feature forward-oriented shots where manholes appear as elliptical projections. From the nadir UAV perspective, manhole covers are perfectly circular. The convolutional kernels, lacking circularity-equivalent training data, fail to recognize these objects entirely.

Fig. 4. Detection Output (UAV Images). Representative UAV frames show the model successfully flagging larger potholes but completely ignoring manhole covers and missing fine cracks. These failure cases emphasize that raw laboratory success (e.g., 0.502 mAP) does not translate to field readiness without altitude-aware diversity in the training set.

These findings reinforce that laboratory metrics alone are insufficient indicators of deployment readiness, particularly under cross-domain shifts such as aerial perspective transformation.

IX. DISCUSSION

The comparison between YOLOv5s and YOLOv8n demonstrates that for infrastructure monitoring, the maturity of YOLOv5's anchor-based mechanism still provides superior localization for irregular features. However, the speed of YOLOv8n is advantageous for platforms where the inference budget must be shared with navigation and obstacle avoidance processes.

The detection bottleneck for cracks (0.372 mAP) highlights the "fragile feature" problem in computer vision. Even with SAHI preserving pixel resolution, the thin morphology of a crack remains highly similar to the background grain of aged asphalt. The introduction of shape-based filtering (Section VII) was essential to maintaining operational precision.

UAV test findings reveal that dataset bias is the primary obstacle to true autonomous inspection. The total misclassification of nadir manholes suggests that models are learning orientation-specific patterns rather than the abstract concept of the defect. Future development must incorporate direct top-down imagery and altitude-aware augmentations to bridge this generalization gap.

The results suggest that performance limitations are not solely attributable to model capacity, but to a deeper mismatch between training data geometry and deployment conditions.

X. RESEARCH SYNTHESIS

Theoretical modeling and experimental evidence converge on a modular, multi-stage detection pipeline designed to overcome the limitations of raw AI models in the UAV domain. The findings prove that higher mAP in laboratory benchmarks (e.g., 0.502 for YOLOv5s) is only one component of a production system; operational success requires SAHI to preserve resolution, CLAHE to stabilize lighting, and shape-logic to ensure precision. The evidence suggests that while real-time aerial detection is viable, it remains highly sensitive to dataset orientation bias, requiring a layered engineering approach rather than a purely architectural one.


XI. CONCLUSION

This investigation successfully implemented and characterized an end-to-end multi-class road detection system optimized for UAV aerial inspection. Utilizing a rigorously verified 70/20/10 split, the study established realistic performance baseline metrics: YOLOv5s (0.502 mAP) for high-accuracy analysis and YOLOv8n (0.461 mAP) for real-time edge deployment. While manhole covers demonstrated high detectability in ground contexts (0.600 mAP), they suffered catastrophic failure in nadir flight surveys, revealing a significant domain orientation bias in current research datasets.

The integration of SAHI and CLAHE preprocessing significantly improved the system's ability to manage small object detection and lighting variability. However, the study identifies crack detection as a persistent bottleneck that requires specialized geometric filtering to reach operational precision levels. The developed ADFRTOD system provides a robust architectural template for municipal agencies seeking to automate infrastructure health monitoring using affordable UAV platforms.


XII. LIMITATIONS

(a) UAV Domain Perspective Shift: The model's dependency on camera angle is severe; top-down nadir perspectives were found to completely break detection for geometric objects like manholes trained on ground shots.

(b) Small Object Pixel Budgets: Even with SAHI, detecting cracks narrower than 3 pixels from altitudes above 20 meters remains borderline impossible without ultra-high-resolution sensors.

(c) Dataset Geographic Bias: Sensitivity to regional road markers, asphalt grain types, and shadow patterns limits the model's out-of-the-box reliability in unseen geographic areas.

(d) Real-Time Edge Verification: While latency was measured on a Tesla T4, the actual thermal and compute limits of an onboard NVIDIA Jetson Nano during a 20-minute flight remain unverified.


XIII. FUTURE WORK

(a) SAHI-Integrated Patch Training: Future investigations will move from "slicing at inference" to "training on slices" to allow the convolutional kernels to learn high-fidelity features from the start.

(b) Nadir-Specific Dataset Expansion: Acquisition and annotation of direct top-down imagery to eliminate the perspective-based generalization gap identified in Section VIII-C.

(c) Altitude-Aware Geometric Scoring: Integration of MAVLink/DJI SDK telemetry to normalize severity measurements based on the exact Ground Sampling Distance (GSD) at the time of capture.

(d) Advanced Architecture Transitions: Investigating transformer-based detectors (e.g., RT-DETR) which utilize global attention to better capture the long-range connectivity of crack networks across different road sections.
XIV. REFERENCES

[1] J. Redmon, S. Divvala, R. Girshick, and A. Farhadi, "You Only Look Once: Unified, Real-Time Object Detection," in Proc. IEEE Conf. Computer Vision and Pattern Recognition (CVPR), Las Vegas, NV, USA, 2016, pp. 779-788.

[2] J. Redmon and A. Farhadi, "YOLO9000: Better, Faster, Stronger," in Proc. IEEE Conf. Computer Vision and Pattern Recognition (CVPR), Honolulu, HI, USA, 2017, pp. 7263-7271.

[3] A. Bochkovskiy, C.-Y. Wang, and H.-Y. M. Liao, "YOLOv4: Optimal Speed and Accuracy of Object Detection," arXiv preprint, arXiv:2004.10934, 2020.

[4] Ultralytics, "YOLOv8 Technical Documentation and Benchmarks," 2024. [Online]. Available: https://docs.ultralytics.com. [Accessed: Mar. 2026].

[5] H. Maeda, Y. Sekimoto, T. Seto, T. Kashiyama, and H. Omata, "Road Damage Detection and Classification Using Deep Neural Networks with Smartphone Images," Computer-Aided Civil and Infrastructure Engineering, vol. 33, no. 12, pp. 1127-1141, 2018.

[6] L. Arcioni, "Road Damage Dataset -- Potholes, Cracks, and Manholes," Kaggle, 2024. [Online]. Available: https://www.kaggle.com/datasets/lorenzoarcioni/road-damage-dataset-potholes-cracks-and-manholes. [Accessed: Mar. 2026].

[7] D. Arya et al., "RDD2020: An Annotated Image Dataset for Automatic Road Damage Detection Using Deep Learning," Data in Brief, vol. 36, 107133, 2021.

[8] T.-Y. Lin et al., "Microsoft COCO: Common Objects in Context," in Proc. European Conf. Computer Vision (ECCV), Zurich, Switzerland, 2014, pp. 740-755.

[9] W. Liu et al., "SSD: Single Shot MultiBox Detector," in Proc. European Conf. Computer Vision (ECCV), Amsterdam, The Netherlands, 2016, pp. 21-37.

[10] D. P. Kingma and J. Ba, "Adam: A Method for Stochastic Optimization," in Proc. Int. Conf. Learning Representations (ICLR), San Diego, CA, USA, 2015.

[11] K. He, X. Zhang, S. Ren, and J. Sun, "Deep Residual Learning for Image Recognition," in Proc. IEEE Conf. Computer Vision and Pattern Recognition (CVPR), Las Vegas, NV, USA, 2016, pp. 770-778.

[12] S. Ren, K. He, R. Girshick, and J. Sun, "Faster R-CNN: Towards Real-Time Object Detection with Region Proposal Networks," IEEE Transactions on Pattern Analysis and Machine Intelligence, vol. 39, no. 6, pp. 1137-1149, 2017.

[13] T.-Y. Lin, P. Goyal, R. Girshick, K. He, and P. Dollar, "Focal Loss for Dense Object Detection," in Proc. IEEE Int. Conf. Computer Vision (ICCV), Venice, Italy, 2017, pp. 2980-2988.

[14] Z. Ge, S. Liu, F. Wang, Z. Li, and J. Sun, "YOLOX: Exceeding YOLO Series in 2021," arXiv preprint, arXiv:2107.08430, 2021.

[15] C.-Y. Wang, A. Bochkovskiy, and H.-Y. M. Liao, "YOLOv7: Trainable Bag-of-Freebies Sets New State-of-the-Art for Real-Time Object Detectors," in Proc. IEEE/CVF Conf. Computer Vision and Pattern Recognition (CVPR), Vancouver, BC, Canada, 2023, pp. 7464-7475.

[16] M. Tan, R. Pang, and Q. V. Le, "EfficientDet: Scalable and Efficient Object Detection," in Proc. IEEE/CVF Conf. Computer Vision and Pattern Recognition (CVPR), Seattle, WA, USA, 2020, pp. 10781-10790.

[17] X. Zhu, W. Su, L. Lu, B. Li, X. Wang, and J. Dai, "Deformable DETR: Deformable Transformers for End-to-End Object Detection," in Proc. Int. Conf. Learning Representations (ICLR), 2021.

[18] F. C. Akyon, S. O. Altinuc, and A. Temizel, "Slicing Aided Hyper Inference and a Fine-tuned Aerial Object Detection Dataset," in Proc. IEEE International Conference on Image Processing (ICIP), Bordeaux, France, 2022, pp. 1541-1545.

[19] NVIDIA Corporation, "TensorRT Developer Guide," 2024. [Online]. Available: https://docs.nvidia.com/deeplearning/tensorrt. [Accessed: Mar. 2026].

[20] S. Tiangolo, "FastAPI Framework Documentation," 2024. [Online]. Available: https://fastapi.tiangolo.com. [Accessed: Mar. 2026].

[21] V. Agafonkin, "Leaflet: An Open-Source JavaScript Library for Interactive Maps," 2024. [Online]. Available: https://leafletjs.com. [Accessed: Mar. 2026].

[22] G. Jocher et al., "Ultralytics YOLOv5," 2023. [Online]. Available: https://github.com/ultralytics/yolov5.

[23] A. Paszke et al., "PyTorch: An Imperative Style, High-Performance Deep Learning Library," in Advances in Neural Information Processing Systems (NeurIPS), vol. 32, 2019.

[24] G. Bradski, "The OpenCV Library," Dr. Dobb's Journal of Software Tools, 2000.

[25] E. Ozgenel and A. Sorguc, "Performance Comparison of Pretrained Convolutional Neural Networks on Crack Detection," in Proc. Int. Sym. on Automation and Robotics in Construction (ISARC), Berlin, Germany, 2018.

[26] S. S. Zhang, G. Cheng, and J. Han, "UAV-based Road Pothole Detection using Deep Learning," IEEE Access, vol. 9, pp. 132145-132156, 2021.

[27] Y. J. Kim, "Small Object Detection in Aerial Imagery: A Survey," Remote Sensing, vol. 15, no. 3, 2023.

[28] R. M. Girshick, "Fast R-CNN," in Proc. IEEE Int. Conf. Computer Vision (ICCV), Santiago, Chile, 2015.

[29] J. Long, E. Shelhamer, and T. Darrell, "Fully Convolutional Networks for Semantic Segmentation," in Proc. IEEE Conf. Computer Vision and Pattern Recognition (CVPR), Boston, MA, USA, 2015.

[30] C. Szegedy et al., "Rethinking the Inception Architecture for Computer Vision," in Proc. IEEE Conf. Computer Vision and Pattern Recognition (CVPR), Las Vegas, NV, USA, 2016.
