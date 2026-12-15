import React from 'react';
import { TestResult } from '../types';

interface Props {
    results: TestResult[];
    onViewDetail: (result: TestResult) => void;
}

const ResultTable: React.FC<Props> = ({ results, onViewDetail }) => {
    return (
        <div className="overflow-x-auto bg-white dark:bg-gray-800 rounded-lg shadow">
            <table className="w-full text-left">
                <thead className="bg-gray-50 dark:bg-gray-700 text-gray-600 dark:text-gray-300 uppercase text-xs">
                    <tr>
                        <th className="p-4">Status</th>
                        <th className="p-4">Test Name</th>
                        <th className="p-4">Duration</th>
                        <th className="p-4">Time</th>
                        <th className="p-4">Screenshot</th>
                        <th className="p-4">Action</th>
                    </tr>
                </thead>
                <tbody className="divide-y divide-gray-200 dark:divide-gray-700">
                    {results.map((res) => (
                        <tr key={res.id} className="hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors">
                            {/* Status badge */}
                            <td className="p-4">
                                <span className={`px-2 py-1 rounded text-xs font-bold ${
                                    res.status === 'PASS'
                                        ? 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200'
                                        : 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200'
                                }`}>
                                    {res.status}
                                </span>
                            </td>

                            {/* Test name */}
                            <td className="p-4 text-gray-800 dark:text-gray-200 max-w-xs truncate" title={res.testName}>
                                {res.testName}
                            </td>

                            {/* Duration */}
                            <td className="p-4 text-gray-600 dark:text-gray-400">
                                {res.duration.toFixed(2)}s
                            </td>

                            {/* Timestamp */}
                            <td className="p-4 text-gray-600 dark:text-gray-400 whitespace-nowrap">
                                {new Date(res.timestamp).toLocaleString()}
                            </td>

                            {/* Screenshot thumbnail */}
                            <td className="p-4">
                                {res.screenshotBase64 ? (
                                    <button
                                        onClick={() => onViewDetail(res)}
                                        className="group relative flex items-center gap-1.5"
                                        title="Click to view screenshot"
                                    >
                                        {/* Tiny thumbnail */}
                                        <div className={`w-10 h-7 rounded overflow-hidden border-2 shadow-sm flex-shrink-0 transition-transform group-hover:scale-110 ${
                                            res.screenshotType === 'pass' || res.status === 'PASS'
                                                ? 'border-green-400 dark:border-green-600'
                                                : 'border-red-400 dark:border-red-600'
                                        }`}>
                                            <img
                                                src={`data:image/png;base64,${res.screenshotBase64}`}
                                                alt="screenshot thumbnail"
                                                className="w-full h-full object-cover object-top"
                                            />
                                        </div>
                                        {/* Camera icon badge */}
                                        <span className={`text-xs font-medium ${
                                            res.screenshotType === 'pass' || res.status === 'PASS'
                                                ? 'text-green-600 dark:text-green-400'
                                                : 'text-red-500 dark:text-red-400'
                                        }`}>
                                            📷
                                        </span>
                                    </button>
                                ) : (
                                    <span className="text-gray-300 dark:text-gray-600 text-sm" title="No screenshot">—</span>
                                )}
                            </td>

                            {/* View detail */}
                            <td className="p-4">
                                <button
                                    onClick={() => onViewDetail(res)}
                                    className="text-blue-600 dark:text-blue-400 hover:underline text-sm font-medium"
                                >
                                    View
                                </button>
                            </td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default ResultTable;
