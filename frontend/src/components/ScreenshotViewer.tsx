import React, { useState } from 'react';

interface Props {
    base64: string;
    type?: 'pass' | 'fail';   // determines label and badge colour
}

const ScreenshotViewer: React.FC<Props> = ({ base64, type }) => {
    const [expanded, setExpanded] = useState(false);

    if (!base64) {
        return (
            <div className="p-6 text-center text-gray-400 bg-gray-50 dark:bg-gray-900/50 rounded-lg border border-dashed border-gray-200 dark:border-gray-700">
                <span className="text-2xl block mb-1">📷</span>
                No screenshot captured
            </div>
        );
    }

    const isPass = type === 'pass';

    const badgeClass = isPass
        ? 'bg-green-100 text-green-800 dark:bg-green-900/50 dark:text-green-300 border border-green-200 dark:border-green-700'
        : 'bg-red-100 text-red-800 dark:bg-red-900/50 dark:text-red-300 border border-red-200 dark:border-red-700';

    const borderClass = isPass
        ? 'border-green-300 dark:border-green-700'
        : 'border-red-300 dark:border-red-700';

    const label = isPass ? '✅ Screenshot — PASS' : '❌ Screenshot — FAIL';

    return (
        <div className="mt-2 space-y-2">
            {/* Header row */}
            <div className="flex items-center justify-between">
                <span className={`text-xs font-semibold px-2 py-0.5 rounded-full ${badgeClass}`}>
                    {label}
                </span>
                <button
                    onClick={() => setExpanded(v => !v)}
                    className="text-xs text-blue-500 hover:underline"
                >
                    {expanded ? 'Collapse' : 'Expand'}
                </button>
            </div>

            {/* Thumbnail always visible */}
            <div
                className={`rounded-lg overflow-hidden border ${borderClass} cursor-pointer transition-all`}
                onClick={() => setExpanded(v => !v)}
                title={expanded ? 'Click to collapse' : 'Click to expand'}
            >
                <img
                    src={`data:image/png;base64,${base64}`}
                    alt={isPass ? 'Pass screenshot' : 'Fail screenshot'}
                    className={`w-full h-auto object-cover transition-all duration-300 ${expanded ? '' : 'max-h-40 object-top'}`}
                />
            </div>

            {expanded && (
                <a
                    href={`data:image/png;base64,${base64}`}
                    download={`screenshot-${type ?? 'result'}.png`}
                    className="inline-flex items-center gap-1 text-xs text-blue-500 hover:underline"
                >
                    ⬇ Download PNG
                </a>
            )}
        </div>
    );
};

export default ScreenshotViewer;
