"""Experiment Agent - Runs controlled experiments in sandbox
Tests hypotheses and learns from results
"""

import asyncio
import subprocess
import tempfile
import os
import shutil
import json
import time
import uuid
import logging
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from pathlib import Path
import hashlib
import sys

from .base_agent import BaseAgent, Task, AgentCapability


@dataclass
class Experiment:
    """Represents a controlled experiment"""
    id: str
    hypothesis: str
    code: str
    language: str
    expected_result: Any
    actual_result: Any = None
    status: str = "pending"  # pending, running, success, failed, error
    start_time: float = field(default_factory=time.time)
    end_time: Optional[float] = None
    execution_time: Optional[float] = None
    error_message: Optional[str] = None
    metrics: Dict[str, float] = field(default_factory=dict)
    safety_level: int = 1  # 1-5, higher = more restricted


@dataclass
class ExperimentResult:
    """Result of an experiment execution"""
    experiment_id: str
    success: bool
    output: str
    error: str
    execution_time: float
    memory_usage: float
    cpu_usage: float
    return_code: int
    metrics: Dict[str, Any]


class ExperimentAgent(BaseAgent):
    """Agent untuk menjalankan eksperimen terkontrol"""

    def __init__(self):
        super().__init__("Experiment Agent", "experiment-agent")

        # Experiment management
        self.experiments: Dict[str, Experiment] = {}
        self.experiment_history: List[ExperimentResult] = []
        self.max_history = 100

        # Sandbox settings
        self.sandbox_dir = None
        self.max_execution_time = 30  # seconds
        self.max_memory_usage = 100  # MB
        self.allowed_languages = ["python", "javascript", "bash"]

        # Resource monitoring
        self.current_experiments = 0
        self.max_concurrent = 3

        # Safety settings
        self.safety_rules = {
            "no_network": True,
            "no_file_system": True,
            "no_system_calls": True,
            "max_memory": 100 * 1024 * 1024,  # 100MB
            "max_cpu_time": 30  # seconds
        }

        # Initialize capabilities
        self._setup_capabilities()

    def _setup_capabilities(self) -> None:
        """Setup agent capabilities"""
        self.capabilities = [
            AgentCapability(
                name="code_execution",
                description="Execute code in controlled sandbox",
                complexity=0.8,
                resource_usage=0.7,
                dependencies=["python_interpreter", "sandbox"]
            ),
            AgentCapability(
                name="hypothesis_testing",
                description="Test hypotheses with controlled experiments",
                complexity=0.9,
                resource_usage=0.6,
                dependencies=["code_execution", "result_analysis"]
            ),
            AgentCapability(
                name="performance_testing",
                description="Measure code performance metrics",
                complexity=0.7,
                resource_usage=0.5,
                dependencies=["code_execution", "monitoring"]
            ),
            AgentCapability(
                name="safety_validation",
                description="Validate experiments against safety rules",
                complexity=0.6,
                resource_usage=0.2,
                dependencies=["rule_engine", "security_checker"]
            )
        ]

    async def initialize(self) -> None:
        """Initialize experiment agent"""
        await super().initialize()

        self.logger.info("🧪 Initializing Experiment Agent...")

        # Create sandbox directory
        self.sandbox_dir = Path("experiments/sandbox")
        self.sandbox_dir.mkdir(parents=True, exist_ok=True)

        # Setup resource monitoring
        await self._setup_monitoring()

        self.logger.info("✅ Experiment Agent ready")

    async def _setup_monitoring(self) -> None:
        """Setup resource monitoring"""
        # Initialize monitoring tools
        try:
            import psutil
            self.psutil_available = True
        except ImportError:
            self.psutil_available = False
            self.logger.warning("psutil not available, limited monitoring")

    async def process_task(self, task: Task) -> Dict:
        """Process experiment-related tasks"""
        task_type = task.parameters.get("type", "unknown")

        try:
            if task_type == "run_experiment":
                return await self._run_experiment(task.parameters)
            elif task_type == "test_hypothesis":
                return await self._test_hypothesis(task.parameters)
            elif task_type == "benchmark_code":
                return await self._benchmark_code(task.parameters)
            elif task_type == "generate_experiment":
                return await self._generate_experiment(task.parameters)
            elif task_type == "analyze_results":
                return await self._analyze_experiment_results(task.parameters)
            elif task_type == "validate_safety":
                return await self._validate_experiment_safety(task.parameters)
            else:
                return {"error": f"Unknown task type: {task_type}"}

        except Exception as e:
            self.logger.error(f"Error processing experiment task: {e}")
            return {"error": str(e)}

    async def _run_experiment(self, params: Dict) -> Dict:
        """Run a code experiment"""
        code = params.get("code")
        language = params.get("language", "python")
        hypothesis = params.get("hypothesis", "No hypothesis")
        expected_result = params.get("expected_result")

        if not code:
            return {"error": "Code required for experiment"}

        # Create experiment
        experiment = Experiment(
            id=str(uuid.uuid4()),
            hypothesis=hypothesis,
            code=code,
            language=language,
            expected_result=expected_result
        )

        # Validate safety
        safety_check = await self._validate_experiment_safety({
            "code": code,
            "language": language
        })

        if not safety_check.get("safe", False):
            return {"error": "Experiment failed safety validation", "reasons": safety_check.get("reasons", [])}

        # Check concurrency
        if self.current_experiments >= self.max_concurrent:
            return {"error": "Too many concurrent experiments"}

        self.current_experiments += 1
        self.experiments[experiment.id] = experiment

        try:
            # Execute experiment
            result = await self._execute_code(code, language)

            # Update experiment
            experiment.actual_result = result.output
            experiment.status = "success" if result.success else "failed"
            experiment.end_time = time.time()
            experiment.execution_time = result.execution_time
            experiment.metrics = {
                "memory_usage": result.memory_usage,
                "cpu_usage": result.cpu_usage
            }

            # Store result
            self.experiment_history.append(result)
            if len(self.experiment_history) > self.max_history:
                self.experiment_history.pop(0)

            return {
                "experiment_id": experiment.id,
                "success": result.success,
                "output": result.output,
                "error": result.error,
                "execution_time": result.execution_time,
                "metrics": experiment.metrics
            }

        except Exception as e:
            experiment.status = "error"
            experiment.error_message = str(e)
            self.logger.error(f"Experiment {experiment.id} failed: {e}")
            return {"error": str(e)}

        finally:
            self.current_experiments -= 1

    async def _execute_code(self, code: str, language: str) -> ExperimentResult:
        """Execute code in sandbox"""
        start_time = time.time()

        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', suffix=self._get_file_extension(language),
                                        delete=False, dir=self.sandbox_dir) as f:
            f.write(code)
            temp_file = f.name

        try:
            # Monitor resources
            process = None
            memory_usage = 0
            cpu_usage = 0

            if language == "python":
                # Execute Python code
                cmd = [sys.executable, "-u", temp_file]
                process = await asyncio.create_subprocess_exec(
                    *cmd,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                    cwd=self.sandbox_dir
                )

                # Execute with timeout
                try:
                    stdout, stderr = await asyncio.wait_for(
                        process.communicate(),
                        timeout=self.max_execution_time
                    )
                    return_code = process.returncode
                except asyncio.TimeoutError:
                    process.kill()
                    await process.wait()
                    return ExperimentResult(
                        experiment_id="",
                        success=False,
                        output="",
                        error="Execution timeout",
                        execution_time=self.max_execution_time,
                        memory_usage=memory_usage,
                        cpu_usage=cpu_usage,
                        return_code=-1,
                        metrics={}
                    )

            elif language == "javascript":
                # Execute JavaScript with Node.js if available
                cmd = ["node", temp_file]
                process = await asyncio.create_subprocess_exec(
                    *cmd,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                    cwd=self.sandbox_dir
                )

                try:
                    stdout, stderr = await asyncio.wait_for(
                        process.communicate(),
                        timeout=self.max_execution_time
                    )
                    return_code = process.returncode
                except asyncio.TimeoutError:
                    process.kill()
                    await process.wait()
                    return ExperimentResult(
                        experiment_id="",
                        success=False,
                        output="",
                        error="Execution timeout",
                        execution_time=self.max_execution_time,
                        memory_usage=memory_usage,
                        cpu_usage=cpu_usage,
                        return_code=-1,
                        metrics={}
                    )

            elif language == "bash":
                # Execute bash script
                cmd = ["bash", temp_file]
                process = await asyncio.create_subprocess_exec(
                    *cmd,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                    cwd=self.sandbox_dir
                )

                try:
                    stdout, stderr = await asyncio.wait_for(
                        process.communicate(),
                        timeout=self.max_execution_time
                    )
                    return_code = process.returncode
                except asyncio.TimeoutError:
                    process.kill()
                    await process.wait()
                    return ExperimentResult(
                        experiment_id="",
                        success=False,
                        output="",
                        error="Execution timeout",
                        execution_time=self.max_execution_time,
                        memory_usage=memory_usage,
                        cpu_usage=cpu_usage,
                        return_code=-1,
                        metrics={}
                    )

            else:
                return ExperimentResult(
                    experiment_id="",
                    success=False,
                    output="",
                    error=f"Unsupported language: {language}",
                    execution_time=0,
                    memory_usage=0,
                    cpu_usage=0,
                    return_code=-1,
                    metrics={}
                )

            # Parse output
            output = stdout.decode() if stdout else ""
            error = stderr.decode() if stderr else ""
            success = return_code == 0

            execution_time = time.time() - start_time

            # Get resource usage if available
            if self.psutil_available and process:
                try:
                    p = psutil.Process(process.pid)
                    memory_usage = p.memory_info().rss / (1024 * 1024)  # MB
                    cpu_usage = p.cpu_percent()
                except:
                    pass

            return ExperimentResult(
                experiment_id="",
                success=success,
                output=output,
                error=error,
                execution_time=execution_time,
                memory_usage=memory_usage,
                cpu_usage=cpu_usage,
                return_code=return_code,
                metrics={}
            )

        finally:
            # Clean up temporary file
            try:
                os.unlink(temp_file)
            except:
                pass

    def _get_file_extension(self, language: str) -> str:
        """Get file extension for language"""
        extensions = {
            "python": ".py",
            "javascript": ".js",
            "typescript": ".ts",
            "bash": ".sh",
            "shell": ".sh"
        }
        return extensions.get(language, ".txt")

    async def _test_hypothesis(self, params: Dict) -> Dict:
        """Test a specific hypothesis with experiment"""
        hypothesis = params.get("hypothesis")
        test_code = params.get("test_code")
        control_code = params.get("control_code")

        if not hypothesis or not test_code:
            return {"error": "Hypothesis and test code required"}

        # Run test experiment
        test_result = await self._run_experiment({
            "code": test_code,
            "hypothesis": hypothesis,
            "language": params.get("language", "python")
        })

        # Run control experiment if provided
        control_result = None
        if control_code:
            control_result = await self._run_experiment({
                "code": control_code,
                "hypothesis": f"Control for: {hypothesis}",
                "language": params.get("language", "python")
            })

        # Compare results
        comparison = {
            "hypothesis": hypothesis,
            "test_result": test_result,
            "control_result": control_result,
            "supported": None
        }

        # Simple comparison logic
        if test_result.get("success") and control_result and control_result.get("success"):
            # Compare execution times or outputs
            test_time = test_result.get("execution_time", 0)
            control_time = control_result.get("execution_time", 0)

            if "faster" in hypothesis.lower():
                comparison["supported"] = test_time < control_time
            elif "slower" in hypothesis.lower():
                comparison["supported"] = test_time > control_time

        return comparison

    async def _benchmark_code(self, params: Dict) -> Dict:
        """Benchmark code performance"""
        code = params.get("code")
        iterations = params.get("iterations", 10)
        language = params.get("language", "python")

        if not code:
            return {"error": "Code required for benchmarking"}

        results = []
        total_time = 0

        for i in range(iterations):
            result = await self._execute_code(code, language)
            results.append({
                "iteration": i + 1,
                "success": result.success,
                "execution_time": result.execution_time,
                "memory_usage": result.memory_usage
            })

            if result.success:
                total_time += result.execution_time

        # Calculate statistics
        successful_results = [r for r in results if r["success"]]

        if successful_results:
            times = [r["execution_time"] for r in successful_results]
            memory_usage = [r["memory_usage"] for r in successful_results]

            stats = {
                "iterations": iterations,
                "successful": len(successful_results),
                "average_time": sum(times) / len(times),
                "min_time": min(times),
                "max_time": max(times),
                "total_time": total_time,
                "average_memory": sum(memory_usage) / len(memory_usage) if memory_usage else 0
            }
        else:
            stats = {
                "iterations": iterations,
                "successful": 0,
                "error": "All iterations failed"
            }

        return {
            "benchmark_results": results,
            "statistics": stats
        }

    async def _generate_experiment(self, params: Dict) -> Dict:
        """Generate experiment based on hypothesis or goal"""
        goal = params.get("goal")
        hypothesis = params.get("hypothesis")
        context = params.get("context", {})

        if not goal and not hypothesis:
            return {"error": "Goal or hypothesis required"}

        # Generate experiment code
        experiment_code = await self._generate_experiment_code(goal, hypothesis, context)

        return {
            "experiment_code": experiment_code,
            "goal": goal,
            "hypothesis": hypothesis,
            "language": "python"  # Default to Python
        }

    async def _generate_experiment_code(self, goal: str, hypothesis: str, context: Dict) -> str:
        """Generate code for experiment"""
        # This would use the AGI's reasoning to generate appropriate code
        # For now, provide simple templates

        if hypothesis:
            # Code to test hypothesis
            code = f'''# Experiment to test hypothesis: {hypothesis}

import time
import sys

def run_experiment():
    """Test the hypothesis"""
    print("Testing hypothesis...")

    # TODO: Implement actual test based on hypothesis
    result = "Not implemented"

    print(f"Result: {{result}}")
    return result

if __name__ == "__main__":
    start_time = time.time()
    try:
        result = run_experiment()
        print(f"Success: {{result}}")
    except Exception as e:
        print(f"Error: {{e}}")
        sys.exit(1)
    finally:
        print(f"Execution time: {{time.time() - start_time:.2f}} seconds")
'''
        else:
            # Code to achieve goal
            code = f'''# Experiment to achieve goal: {goal}

import time
import sys

def achieve_goal():
    """Achieve the goal"""
    print("Working towards goal...")

    # TODO: Implement goal achievement
    result = "Not implemented"

    print(f"Result: {{result}}")
    return result

if __name__ == "__main__":
    start_time = time.time()
    try:
        result = achieve_goal()
        print(f"Success: {{result}}")
    except Exception as e:
        print(f"Error: {{e}}")
        sys.exit(1)
    finally:
        print(f"Execution time: {{time.time() - start_time:.2f}} seconds")
'''

        return code

    async def _analyze_experiment_results(self, params: Dict) -> Dict:
        """Analyze experiment results for insights"""
        experiment_ids = params.get("experiment_ids", [])
        analysis_type = params.get("type", "summary")

        if not experiment_ids:
            # Use recent experiments
            experiment_ids = [r.experiment_id for r in self.experiment_history[-10:]]

        results = []
        for exp_id in experiment_ids:
            for result in self.experiment_history:
                if result.experiment_id == exp_id:
                    results.append(result)
                    break

        if not results:
            return {"error": "No results found"}

        # Analyze based on type
        if analysis_type == "summary":
            return await self._summarize_results(results)
        elif analysis_type == "performance":
            return await self._analyze_performance(results)
        elif analysis_type == "patterns":
            return await self._find_patterns(results)
        else:
            return {"results": results}

    async def _summarize_results(self, results: List[ExperimentResult]) -> Dict:
        """Summarize experiment results"""
        total = len(results)
        successful = sum(1 for r in results if r.success)
        avg_time = sum(r.execution_time for r in results) / total if total > 0 else 0
        avg_memory = sum(r.memory_usage for r in results) / total if total > 0 else 0

        return {
            "total_experiments": total,
            "successful": successful,
            "success_rate": successful / total if total > 0 else 0,
            "average_execution_time": avg_time,
            "average_memory_usage": avg_memory,
            "total_execution_time": sum(r.execution_time for r in results)
        }

    async def _analyze_performance(self, results: List[ExperimentResult]) -> Dict:
        """Analyze performance metrics"""
        if not results:
            return {"error": "No results to analyze"}

        execution_times = [r.execution_time for r in results]
        memory_usage = [r.memory_usage for r in results]

        return {
            "execution_time": {
                "min": min(execution_times),
                "max": max(execution_times),
                "average": sum(execution_times) / len(execution_times),
                "median": sorted(execution_times)[len(execution_times) // 2]
            },
            "memory_usage": {
                "min": min(memory_usage),
                "max": max(memory_usage),
                "average": sum(memory_usage) / len(memory_usage),
                "median": sorted(memory_usage)[len(memory_usage) // 2]
            }
        }

    async def _find_patterns(self, results: List[ExperimentResult]) -> Dict:
        """Find patterns in experiment results"""
        patterns = []

        # Check for common failure patterns
        failures = [r for r in results if not r.success]
        if failures:
            common_errors = {}
            for failure in failures:
                error_type = failure.error.split(':')[0] if failure.error else "unknown"
                common_errors[error_type] = common_errors.get(error_type, 0) + 1

            if common_errors:
                patterns.append({
                    "type": "common_failures",
                    "patterns": common_errors
                })

        # Check for performance patterns
        slow_experiments = [r for r in results if r.execution_time > 10]
        if len(slow_experiments) > len(results) * 0.3:
            patterns.append({
                "type": "slow_performance",
                "percentage": len(slow_experiments) / len(results)
            })

        return {"patterns": patterns}

    async def _validate_experiment_safety(self, params: Dict) -> Dict:
        """Validate experiment against safety rules"""
        code = params.get("code", "")
        language = params.get("language", "python")

        violations = []
        safe = True

        # Check for dangerous imports
        dangerous_imports = {
            "python": ["os.system", "subprocess.run", "eval", "exec", "open"],
            "javascript": ["eval", "Function", "require('child_process')"]
        }

        if language in dangerous_imports:
            for dangerous in dangerous_imports[language]:
                if dangerous in code:
                    violations.append(f"Use of dangerous function: {dangerous}")
                    safe = False

        # Check for file operations
        file_operations = ["open(", "write(", "writeFile", "unlink"]
        for op in file_operations:
            if op in code:
                violations.append(f"File operation detected: {op}")
                safe = False

        # Check for network operations
        network_ops = ["requests.", "urllib.", "http.", "fetch", "socket"]
        for op in network_ops:
            if op in code:
                violations.append(f"Network operation detected: {op}")
                safe = False

        # Check code length
        if len(code) > 10000:  # 10KB limit
            violations.append("Code too long")
            safe = False

        return {
            "safe": safe,
            "violations": violations,
            "safety_level": 1 if safe else 5
        }

    async def shutdown(self) -> None:
        """Shutdown experiment agent"""
        # Clean up sandbox
        if self.sandbox_dir and self.sandbox_dir.exists():
            try:
                shutil.rmtree(self.sandbox_dir)
            except:
                pass

        await super().shutdown()

        self.logger.info(f"Experiment Agent shutdown. Ran {len(self.experiment_history)} experiments")