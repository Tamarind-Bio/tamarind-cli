from enum import Enum


class CompareStat(str, Enum):
    ABS_ERROR = "abs_error"
    ACCURACY = "accuracy"
    AUPRC = "auprc"
    AUROC = "auroc"
    BALANCED_ACCURACY = "balanced_accuracy"
    BIAS = "bias"
    COHENS_D = "cohens_d"
    ENRICHMENT = "enrichment"
    F1 = "f1"
    FN = "fn"
    FP = "fp"
    FPR = "fpr"
    HIT_RATE = "hit_rate"
    KENDALL = "kendall"
    MCC = "mcc"
    MEAN_DIFFERENCE = "mean_difference"
    NPV = "npv"
    PEARSON = "pearson"
    PRECISION = "precision"
    R2 = "r2"
    RECALL = "recall"
    RMSE = "rmse"
    SPEARMAN = "spearman"
    SPECIFICITY = "specificity"
    TN = "tn"
    TP = "tp"
    WITHIN_TOLERANCE = "within_tolerance"

    def __str__(self) -> str:
        return str(self.value)
