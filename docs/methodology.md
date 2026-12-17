# Experiment protocol

Each payment updates history after its own decision. Counts use cumcount, sums remove the current amount and the 24-hour rolling window excludes its right boundary. Prior device and region membership uses first occurrence. History continues across periods. No target encoding, full-period merchant rates or subsequent outcomes enter X.

Train on 55,000 events at natural prevalence. Fit median imputation for logistic regression, forest and isolation on that block. Logistic also scales. Boosting handles missing history directly. A 70-tree depth-limited forest with minimum leaf 35 controls variance. Compare 7 versus 15 leaves for histogram boosting to test interaction complexity while limiting rare-event overfit. Disable internal random early stopping.

Fit a sigmoid on clipped log odds on the following 10,000 events for the winning candidate. Compare candidates by raw AP then precision at 200 on the next 15,000. Keep only positive-slope calibration with lower validation Brier. Validation is reused for threshold search, so validation gains can be optimistic. Freeze choices before accessing final 20,000 outcomes. Assumes immediate mature labels and stable traffic. Introduce embargoes for delayed outcomes in practice.

Validation confusion metrics use 5% before capacity. Holdout metrics use the selected floor. AP uses sklearn average precision, a stepwise PR summary. Precision and recall at K always rank all events. Quantile bins show observed versus mean predicted rates.

For portable explanations without a SHAP dependency, replace each feature with its training median. Global importance averages absolute probability shifts over holdout events. Local signed shifts need not add up and may involve implausible combinations such as changing amount while keeping its ratio fixed.
