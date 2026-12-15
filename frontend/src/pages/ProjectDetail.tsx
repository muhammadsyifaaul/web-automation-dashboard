import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { getProject, getProjectResults, getProjectCases, createProjectCase, updateProjectCase, deleteProjectCase, runTest } from '../services/api';
import { Project, TestResult, ProjectCase } from '../types';
import StatsCard from '../components/StatsCard';
import ResultTable from '../components/ResultTable';
import RunTestButton from '../components/RunTestButton';
import ScreenshotViewer from '../components/ScreenshotViewer';
import { FaArrowLeft, FaGlobe, FaEye } from 'react-icons/fa';

const ProjectDetail: React.FC = () => {
    const { id } = useParams<{ id: string }>();
    const [project, setProject] = useState<Project | null>(null);
    const [results, setResults] = useState<TestResult[]>([]);
    const [projectCases, setProjectCases] = useState<ProjectCase[]>([]);
    const [loading, setLoading] = useState(true);
    const [selectedResult, setSelectedResult] = useState<TestResult | null>(null);
    const [notification, setNotification] = useState<{ message: string; type: 'success' | 'error' | 'warning' } | null>(null);
    const [isSubmitting, setIsSubmitting] = useState(false);


    // Case Form State
    const [showAddCase, setShowAddCase] = useState(false);
    const [editingCaseId, setEditingCaseId] = useState<string | null>(null);
    const [viewingCase, setViewingCase] = useState<ProjectCase | null>(null);
    const [newCase, setNewCase] = useState({ name: '', identifier: '', description: '' });
    const [isSavingCase, setIsSavingCase] = useState(false);

    // Offline Warning State
    const [showOfflineWarning, setShowOfflineWarning] = useState(false);
    const [pendingRun, setPendingRun] = useState<string | null>(null);

    const loadData = async () => {
        if (!id) return;
        try {
            const [projData, resData, casesData] = await Promise.all([
                getProject(id),
                getProjectResults(id),
                getProjectCases(id)
            ]);
            setProject(projData);
            setProjectCases(casesData || []);
            // Sort results descending
            const sortedResults = resData.sort((a, b) => new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime());
            setResults(sortedResults);
        } catch (error) {
            console.error('Failed to load project data', error);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        loadData();
        const interval = setInterval(loadData, 5000); // Poll for updates

        // Clear notification after 3s
        if (notification) {
            const timer = setTimeout(() => setNotification(null), 3000);
            return () => { clearTimeout(timer); clearInterval(interval); };
        }
        return () => clearInterval(interval);
    }, [id, notification]);

    // confirmRun removed (Blocking Logic)


    // Helper to handle execution
    const handleRunTest = async (filter: string = "") => {
        if (isSubmitting) return;
        setIsSubmitting(true);
        try {
            const workerStatus = await import('../services/api').then(m => m.getWorkerStatus());

            if (!workerStatus.online) {
                // Show Custom Modal
                setPendingRun(filter);
                setShowOfflineWarning(true);
                setIsSubmitting(false); // Let user interact with modal
                return;
            }

            // If online, run immediately
            await runTest(project?.id, filter);
            setNotification({ message: 'Job Queued Successfully!', type: 'success' });

        } catch (e: any) {
            console.error(e);
            setNotification({ message: 'Failed to queue job: ' + e.message, type: 'error' });
        } finally {
            if (!showOfflineWarning) setIsSubmitting(false);
        }
    };

    if (loading) return (
        <div className="flex flex-col items-center justify-center min-h-[50vh] gap-4">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 shadow-[0_0_15px_rgba(59,130,246,0.5)]"></div>
            <div className="text-xl font-bold text-blue-500 text-glow animate-pulse">Loading Dashboard...</div>
        </div>
    );
    if (!project) return <div className="p-10 text-center text-red-500">Project Not Found</div>;

    // Calculate stats on the fly
    const safeResults = results || [];
    const totalTests = safeResults.length;
    const passedTests = safeResults.filter(r => r.status === 'PASS').length;
    const passRate = totalTests > 0 ? Math.round((passedTests / totalTests) * 100) : 0;
    const avgDuration = totalTests > 0
        ? (safeResults.reduce((acc, curr) => acc + curr.duration, 0) / totalTests).toFixed(2)
        : '0';

    return (
        <div className="p-6 space-y-6">
            <Link to="/" className="inline-flex items-center text-gray-500 hover:text-blue-600 mb-2">
                <FaArrowLeft className="mr-2" /> Back to Projects
            </Link>

            {/* Notification Toast */}
            {notification && (
                <div className={`fixed top-4 right-4 z-50 px-6 py-3 rounded-xl shadow-lg border animate-fade-in-down ${notification.type === 'success' ? 'bg-green-100 border-green-200 text-green-800' :
                    notification.type === 'warning' ? 'bg-yellow-100 border-yellow-200 text-yellow-800' :
                        'bg-red-100 border-red-200 text-red-800'
                    }`}>
                    <span className="font-bold mr-2">{notification.type === 'success' ? '✓' : '⚠️'}</span>
                    {notification.message}
                </div>
            )}

            {/* Offline Warning Modal */}
            {showOfflineWarning && (
                <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4 z-50 animate-fade-in">
                    <div className="bg-white dark:bg-gray-800 rounded-xl max-w-md w-full shadow-2xl overflow-hidden border border-yellow-200 dark:border-yellow-700/50">
                        <div className="bg-yellow-50 dark:bg-yellow-900/30 p-6 flex flex-col items-center text-center gap-4">
                            <div className="w-16 h-16 bg-yellow-100 dark:bg-yellow-900/50 rounded-full flex items-center justify-center">
                                <span className="text-3xl">⚠️</span>
                            </div>
                            <div>
                                <h3 className="text-xl font-bold text-gray-900 dark:text-white mb-2">Worker Offline</h3>
                                <p className="text-gray-600 dark:text-gray-300">
                                    The Automation Worker is currently offline. <br />
                                    <strong>You cannot queue tests until the worker connects.</strong>
                                </p>
                            </div>
                        </div>
                        <div className="p-6 bg-white dark:bg-gray-800 flex justify-center border-t border-gray-100 dark:border-gray-700">
                            <button
                                onClick={() => {
                                    setShowOfflineWarning(false);
                                    setPendingRun(null);
                                    setIsSubmitting(false);
                                }}
                                className="px-6 py-2 bg-gray-200 hover:bg-gray-300 text-gray-800 dark:bg-gray-700 dark:hover:bg-gray-600 dark:text-white rounded-lg transition-colors font-medium"
                            >
                                Close
                            </button>
                        </div>
                    </div>
                </div>
            )}

            <header className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4 bg-white dark:bg-gray-800 p-6 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700">
                <div>
                    <h1 className="text-3xl font-bold dark:text-white flex items-center gap-3">
                        {project.name}
                        <span className="text-sm font-normal px-2 py-1 bg-blue-100 text-blue-800 rounded-full border border-blue-200">
                            {passRate}% Health
                        </span>
                    </h1>
                    <a href={project.baseUrl} target="_blank" rel="noreferrer" className="text-gray-500 hover:text-blue-500 flex items-center gap-2 mt-1">
                        <FaGlobe /> {project.baseUrl}
                    </a>
                </div>
                <div className="flex items-center gap-4">
                    {/* 
                  Legacy Run Button removed or hidden in favor of Case Manager. 
                  Or we can keep it as a "Quick Run" for the default case.
               */}
                </div>
            </header>

            {/* Stats Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                <StatsCard title="Total Executions" value={totalTests} color="border-blue-500" />
                <StatsCard title="Pass Rate" value={`${passRate}%`} color="border-green-500" />
                <StatsCard title="Avg Duration" value={`${avgDuration}s`} color="border-yellow-500" />
                <StatsCard title="Last Run" value={results[0] ? new Date(results[0].timestamp).toLocaleDateString() : 'Never'} color="border-purple-500" />
            </div>

            {/* Case Management Section */}
            <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 overflow-hidden">
                <div className="p-6 border-b border-gray-200 dark:border-gray-700 flex justify-between items-center">
                    <h2 className="text-xl font-bold dark:text-white">Test Cases</h2>
                    <div className="flex gap-2">
                        <button
                            onClick={() => handleRunTest("")}
                            disabled={isSubmitting}
                            className={`px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-colors flex items-center gap-2 ${isSubmitting ? 'opacity-50 cursor-not-allowed' : ''}`}
                        >
                            {isSubmitting && <div className="animate-spin rounded-full h-4 w-4 border-2 border-white border-t-transparent"></div>}
                            Run All Cases
                        </button>
                        <button
                            onClick={() => {
                                setShowAddCase(!showAddCase);
                                setEditingCaseId(null);
                                setNewCase({ name: '', identifier: '', description: '' });
                            }}
                            className="px-4 py-2 bg-gray-100 hover:bg-gray-200 dark:bg-gray-700 dark:hover:bg-gray-600 dark:text-white rounded-lg transition-colors"
                        >
                            {showAddCase ? 'Cancel' : '+ Add Case'}
                        </button>
                    </div>
                </div>

                {showAddCase && (
                    <div className="p-6 bg-gray-50 dark:bg-gray-900/50 border-b border-gray-200 dark:border-gray-700">
                        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                            <input
                                type="text"
                                placeholder="Case Name (e.g. Add Item)"
                                className="px-4 py-2 rounded-lg border border-gray-200 dark:border-gray-700 dark:bg-gray-800 dark:text-white"
                                value={newCase.name}
                                onChange={e => setNewCase({ ...newCase, name: e.target.value })}
                            />
                            <input
                                type="text"
                                placeholder="Identifier (e.g. /add)"
                                className="px-4 py-2 rounded-lg border border-gray-200 dark:border-gray-700 dark:bg-gray-800 dark:text-white"
                                value={newCase.identifier}
                                onChange={e => setNewCase({ ...newCase, identifier: e.target.value })}
                            />
                            <div className="flex gap-2">
                                <input
                                    type="text"
                                    placeholder="Description (Optional)"
                                    className="flex-1 px-4 py-2 rounded-lg border border-gray-200 dark:border-gray-700 dark:bg-gray-800 dark:text-white"
                                    value={newCase.description}
                                    onChange={e => setNewCase({ ...newCase, description: e.target.value })}
                                />
                                <button
                                    onClick={async () => {
                                        if (!newCase.name || !newCase.identifier) return;
                                        setIsSavingCase(true);
                                        try {
                                            if (editingCaseId) {
                                                await updateProjectCase(editingCaseId, newCase);
                                            } else {
                                                await createProjectCase(project.id, newCase);
                                            }
                                            setNewCase({ name: '', identifier: '', description: '' });
                                            setEditingCaseId(null);
                                            setShowAddCase(false);
                                            loadData();
                                        } catch (e) {
                                            console.error(e);
                                            alert("Failed to save case");
                                        } finally {
                                            setIsSavingCase(false);
                                        }
                                    }}
                                    disabled={isSavingCase}
                                    className={`px-4 py-2 bg-green-600 hover:bg-green-700 text-white rounded-lg font-medium flex items-center gap-2 ${isSavingCase ? 'opacity-50 cursor-not-allowed' : ''}`}
                                >
                                    {isSavingCase && <div className="animate-spin rounded-full h-4 w-4 border-2 border-white border-t-transparent"></div>}
                                    {editingCaseId ? 'Update' : 'Save'}
                                </button>
                            </div>
                        </div>
                    </div>
                )}

                <div className="divide-y divide-gray-200 dark:divide-gray-700">
                    {projectCases.length === 0 ? (
                        <div className="p-8 text-center text-gray-500">No cases defined. Add one to get started.</div>
                    ) : (
                        projectCases.map((testCase) => (
                            <div key={testCase.id} className="p-4 flex items-center justify-between hover:bg-gray-50 dark:hover:bg-gray-700/50 transition-colors">
                                <div>
                                    <h3 className="font-medium dark:text-white">{testCase.name}</h3>
                                    <div className="flex items-center gap-2 text-sm text-gray-500">
                                        <code className="bg-gray-100 dark:bg-gray-800 px-2 py-0.5 rounded text-xs font-mono">{testCase.identifier}</code>
                                        <span>{testCase.description}</span>
                                    </div>
                                </div>
                                <div className="flex items-center gap-2">
                                    <button
                                        onClick={() => setViewingCase(testCase)}
                                        className="p-2 text-gray-500 hover:bg-gray-100 dark:hover:bg-gray-800 rounded-lg transition-colors"
                                        title="View Details"
                                    >
                                        <FaEye />
                                    </button>
                                    <button
                                        onClick={() => handleRunTest(testCase.identifier)}
                                        disabled={isSubmitting}
                                        className={`p-2 text-blue-600 hover:bg-blue-50 dark:hover:bg-blue-900/30 rounded-lg transition-colors ${isSubmitting ? 'opacity-50 cursor-not-allowed' : ''}`}
                                        title="Run this case"
                                    >
                                        Run
                                    </button>
                                    <button
                                        onClick={() => {
                                            setNewCase({
                                                name: testCase.name,
                                                identifier: testCase.identifier,
                                                description: testCase.description
                                            });
                                            setEditingCaseId(testCase.id);
                                            setShowAddCase(true);
                                        }}
                                        className="p-2 text-yellow-600 hover:bg-yellow-50 dark:hover:bg-yellow-900/30 rounded-lg transition-colors"
                                        title="Edit this case"
                                    >
                                        Edit
                                    </button>
                                    <button
                                        onClick={async () => {
                                            if (confirm('Delete this case?')) {
                                                await deleteProjectCase(testCase.id);
                                                loadData();
                                            }
                                        }}
                                        className="p-2 text-red-500 hover:bg-red-50 dark:hover:bg-red-900/30 rounded-lg transition-colors"
                                        title="Delete"
                                    >
                                        &times;
                                    </button>
                                </div>
                            </div>
                        ))
                    )}
                </div>
            </div>

            {/* Results Table */}
            <div className="bg-white dark:bg-gray-800 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700 overflow-hidden">
                <div className="p-6 border-b border-gray-200 dark:border-gray-700">
                    <h2 className="text-xl font-bold dark:text-white">Execution History</h2>
                </div>
                <ResultTable
                    results={safeResults}
                    onViewDetail={(res) => setSelectedResult(res)}
                />
            </div>
            {/* Detail Modal */}
            {selectedResult && (
                <div className="fixed inset-0 bg-black/50 flex items-center justify-center p-4 z-50">
                    <div className="bg-white dark:bg-gray-800 rounded-xl w-full max-w-4xl shadow-2xl flex flex-col max-h-[90vh]">
                        <div className="p-6 border-b border-gray-200 dark:border-gray-700 flex justify-between items-center bg-white dark:bg-gray-800 rounded-t-xl z-10 shrink-0">
                            <h2 className="text-2xl font-bold dark:text-white">Test Details</h2>
                            <button onClick={() => setSelectedResult(null)} className="text-gray-500 hover:text-gray-700 dark:hover:text-gray-300 text-2xl">&times;</button>
                        </div>
                        <div className="p-6 space-y-6 overflow-y-auto">
                            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                                {/* ... fields ... */}
                                <div>
                                    <h3 className="text-sm font-semibold text-gray-500 uppercase mb-2">Status</h3>
                                    <span className={`px-3 py-1 rounded-full text-sm font-bold ${selectedResult.status === 'PASS'
                                        ? 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200'
                                        : 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200'
                                        }`}>
                                        {selectedResult.status}
                                    </span>
                                </div>
                                <div>
                                    <h3 className="text-sm font-semibold text-gray-500 uppercase mb-2">Test Name</h3>
                                    <p className="dark:text-white font-medium">{selectedResult.testName}</p>
                                </div>
                                <div>
                                    <h3 className="text-sm font-semibold text-gray-500 uppercase mb-2">Duration</h3>
                                    <p className="dark:text-white">{selectedResult.duration}s</p>
                                </div>
                                <div>
                                    <h3 className="text-sm font-semibold text-gray-500 uppercase mb-2">Time</h3>
                                    <p className="dark:text-white">{new Date(selectedResult.timestamp).toLocaleString()}</p>
                                </div>
                            </div>

                            {selectedResult.message && (
                                <div className={`p-4 rounded-lg ${
                                    selectedResult.status === 'PASS'
                                        ? 'bg-green-50 dark:bg-green-900/20 border border-green-100 dark:border-green-800'
                                        : 'bg-orange-50 dark:bg-orange-900/20 border border-orange-100 dark:border-orange-800'
                                }`}>
                                    <h3 className={`text-sm font-semibold uppercase mb-2 ${
                                        selectedResult.status === 'PASS'
                                            ? 'text-green-600 dark:text-green-400'
                                            : 'text-orange-600 dark:text-orange-400'
                                    }`}>
                                        {selectedResult.status === 'PASS' ? '✅ Message' : '⚠️ Failure Reason'}
                                    </h3>
                                    <p className="dark:text-gray-200 text-gray-800 text-sm leading-relaxed whitespace-pre-wrap break-words">
                                        {selectedResult.message}
                                    </p>
                                </div>
                            )}

                            {selectedResult.errorStack && (
                                <details className="group">
                                    <summary className="cursor-pointer text-sm font-semibold text-red-500 uppercase flex items-center gap-2 select-none">
                                        <span className="group-open:rotate-90 transition-transform inline-block">▶</span>
                                        Error Stack Trace
                                    </summary>
                                    <div className="mt-2 bg-red-50 dark:bg-red-900/20 p-4 rounded-lg overflow-x-auto max-h-56 overflow-y-auto border border-red-100 dark:border-red-800">
                                        <pre className="text-xs text-red-700 dark:text-red-300 font-mono whitespace-pre-wrap break-words">
                                            {selectedResult.errorStack}
                                        </pre>
                                    </div>
                                </details>
                            )}

                            {selectedResult.screenshotBase64 ? (
                                <div>
                                    <h3 className="text-sm font-semibold text-gray-500 uppercase mb-2">Screenshot</h3>
                                    <ScreenshotViewer
                                        base64={selectedResult.screenshotBase64}
                                        type={selectedResult.screenshotType ?? (selectedResult.status === 'PASS' ? 'pass' : 'fail')}
                                    />
                                </div>
                            ) : (
                                <div className="p-8 text-center text-gray-400 bg-gray-50 dark:bg-gray-900/50 rounded-lg border border-dashed border-gray-200 dark:border-gray-700">
                                    No screenshot available (Test passed or image failed to capture)
                                </div>
                            )}
                        </div>
                        <div className="p-6 border-t border-gray-200 dark:border-gray-700 flex justify-end shrink-0 bg-white dark:bg-gray-800 rounded-b-xl">
                            <button
                                onClick={() => setSelectedResult(null)}
                                className="px-6 py-2 bg-gray-100 hover:bg-gray-200 dark:bg-gray-700 dark:hover:bg-gray-600 dark:text-white rounded-lg transition-colors"
                            >
                                Close
                            </button>
                        </div>
                    </div>
                </div>
            )}
            {viewingCase && (
                <div className="fixed inset-0 bg-black/50 flex items-center justify-center p-4 z-50 animate-fade-in">
                    <div className="bg-white dark:bg-gray-800 rounded-xl w-full max-w-md shadow-2xl flex flex-col overflow-hidden animate-scale-in">
                        <div className="p-6 border-b border-gray-200 dark:border-gray-700 flex justify-between items-center bg-gray-50 dark:bg-gray-900/50">
                            <h2 className="text-xl font-bold dark:text-white">Case Details</h2>
                            <button onClick={() => setViewingCase(null)} className="text-gray-500 hover:text-gray-700 dark:hover:text-gray-300 text-2xl">&times;</button>
                        </div>
                        <div className="p-6 space-y-4">
                            <div>
                                <label className="text-xs font-bold text-gray-500 uppercase tracking-wider block mb-1">Name</label>
                                <p className="text-gray-900 dark:text-white font-medium text-lg">{viewingCase.name}</p>
                            </div>
                            <div>
                                <label className="text-xs font-bold text-gray-500 uppercase tracking-wider block mb-1">Identifier</label>
                                <code className="bg-gray-100 dark:bg-gray-900 px-2 py-1 rounded text-blue-600 dark:text-blue-400 font-mono block w-full">
                                    {viewingCase.identifier}
                                </code>
                            </div>
                            <div>
                                <label className="text-xs font-bold text-gray-500 uppercase tracking-wider block mb-1">Description</label>
                                <p className="text-gray-600 dark:text-gray-300 bg-gray-50 dark:bg-gray-900/30 p-3 rounded-lg border border-gray-100 dark:border-gray-700/50">
                                    {viewingCase.description || 'No description provided.'}
                                </p>
                            </div>
                            <div className="pt-2">
                                <label className="text-xs font-bold text-gray-500 uppercase tracking-wider block mb-1">Created At</label>
                                <p className="text-sm text-gray-500 dark:text-gray-400">
                                    {new Date(viewingCase.createdAt).toLocaleString()}
                                </p>
                            </div>
                        </div>
                        <div className="p-4 bg-gray-50 dark:bg-gray-900/50 border-t border-gray-200 dark:border-gray-700 flex justify-end">
                            <button
                                onClick={() => setViewingCase(null)}
                                className="px-4 py-2 bg-white dark:bg-gray-800 border border-gray-300 dark:border-gray-600 rounded-lg hover:bg-gray-50 dark:hover:bg-gray-700 text-gray-700 dark:text-gray-200 transition-colors"
                            >
                                Close
                            </button>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
};

export default ProjectDetail;
